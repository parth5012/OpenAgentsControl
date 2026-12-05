#!/usr/bin/env python3
"""Static checks for PL-T-09: command files, helper syntax and prompt-body audit."""

from __future__ import annotations

import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REPORT = HERE.parent / "static-checks-report.md"
COMMANDS = [
    ROOT / ".opencode/command/prompt.md",
    ROOT / ".opencode/command/prompt-task.md",
    ROOT / ".opencode/command/prompt-thread.md",
]
REQUIRED_SECTIONS = [
    "## Usage",
    "## Arguments",
    "## Examples",
    "## Instructions for Agent",
]
PYTHON_FILES = [
    ROOT / "scripts/prompt_library/client.py",
    HERE / "mock_prompt_api.py",
    HERE / "test_bridge.py",
    HERE / "check_static.py",
]
FIXTURE_MARKER = "BEGIN TEST PROMPT BODY"


def check_commands() -> list[tuple[str, bool, str]]:
    results = []
    for path in COMMANDS:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            results.append((f"{path.relative_to(ROOT)} structure", False, str(exc)))
            continue
        lines = text.splitlines()
        ok = bool(lines) and lines[0] == "---" and "---" in lines[1:]
        detail = "frontmatter present" if ok else "missing description frontmatter"
        missing = [section for section in REQUIRED_SECTIONS if section not in text]
        if missing:
            ok = False
            detail = f"missing sections: {', '.join(missing)}"
        results.append((f"{path.relative_to(ROOT)} structure", ok, detail))
    return results


def check_python() -> list[tuple[str, bool, str]]:
    results = []
    for path in PYTHON_FILES:
        proc = subprocess.run(
            [sys.executable, "-m", "py_compile", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        ok = proc.returncode == 0
        results.append(
            (
                f"{path.relative_to(ROOT)} syntax",
                ok,
                (proc.stderr.strip() or "py_compile clean").replace("|", "\\|"),
            )
        )
    return results


def check_no_prompt_bodies() -> list[tuple[str, bool, str]]:
    if shutil.which("rg") is None:
        return [("prompt body audit (rg)", False, "rg is not installed")]
    proc = subprocess.run(
        [
            "rg",
            "-n",
            "--hidden",
            "-g",
            "!.git/**",
            FIXTURE_MARKER,
            str(ROOT),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode not in (0, 1):
        return [("prompt body audit (rg)", False, f"rg failed: {proc.stderr.strip()}")]
    hits = [line for line in proc.stdout.splitlines() if line.strip()]
    allowed = (
        "docs/wayfinder/15/e2e/",
        "docs/wayfinder/15/e2e-report.md",
        "docs/wayfinder/15/static-checks-report.md",
    )
    unexpected = []
    for line in hits:
        hit_path = Path(line.split(":", 1)[0]).as_posix().removeprefix("./")
        if not any(path in hit_path for path in allowed):
            unexpected.append(line.replace("|", "\\|"))
    ok = not unexpected and bool(hits)
    detail = (
        f"{len(hits)} fixture references, all in test files or report" if ok else str(unexpected)
    )
    return [("prompt body audit (rg)", ok, detail)]


def main() -> int:
    results = check_commands() + check_python() + check_no_prompt_bodies()
    passed = sum(1 for _, ok, _ in results if ok)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = [
        "# Prompt bridge static checks",
        "",
        f"Generated: {now}",
        "",
        f"Result: {passed}/{len(results)} checks passed",
        "",
        "| Check | Result | Evidence |",
        "|---|---|---|",
    ]
    for name, ok, detail in results:
        safe = str(detail).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | `{safe}` |")
    lines += [
        "",
        "The rg audit checks that the fabricated E2E fixture body appears only "
        "inside docs/wayfinder/15/e2e/ and its report. No real prompt text is "
        "copied into the repository.",
        "",
        "## Reproduce",
        "",
        "```bash",
        "python3 docs/wayfinder/15/e2e/check_static.py",
        "```",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Static checks: {passed}/{len(results)} passed. Report: {REPORT}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
