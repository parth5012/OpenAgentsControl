#!/usr/bin/env python3
"""End-to-end checks for the T3/OpenCode prompt bridge.

Run from the repository root:

    python3 docs/wayfinder/15/e2e/test_bridge.py

Writes docs/wayfinder/15/e2e-report.md.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))

from mock_prompt_api import ADMIN_SECRET, start_server, stop_server  # noqa: E402

CLIENT = ROOT / "scripts" / "prompt_library" / "client.py"
REPORT = HERE.parent / "e2e-report.md"

FIXTURE_BODY = "BEGIN TEST PROMPT BODY\nReview {{language}} using {{focus}}.\nEND TEST PROMPT BODY"
EXPECTED_FILLED = "BEGIN TEST PROMPT BODY\nReview python using security.\nEND TEST PROMPT BODY"


class BadEncodingHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return

    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b"\xff\xfe")


def run_client(base: str, *args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLIENT), "--api-base", base, *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )


def seed(base: str, slug: str, body: str, exposed: bool) -> None:
    payload = json.dumps(
        {"slug": slug, "title": slug, "body": body, "expose_as_command": exposed}
    ).encode("utf-8")
    request = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import sys,urllib.request;"
                "u=sys.argv[1];d=sys.argv[2].encode();"
                "r=urllib.request.Request(u,data=d,method='POST',headers={"
                "'Content-Type':'application/json','X-Admin-Secret':sys.argv[3]});"
                "print(urllib.request.urlopen(r).status)"
            ),
            f"{base}/api/prompts",
            payload.decode("utf-8"),
            ADMIN_SECRET,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    if request.stdout.strip() != "201":
        raise AssertionError(f"seed failed: {request.stdout} {request.stderr}")


def set_exposed(base: str, slug: str, exposed: bool) -> None:
    payload = json.dumps({"expose_as_command": exposed}).encode("utf-8")
    subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import sys,urllib.request;"
                "u=sys.argv[1];d=sys.argv[2].encode();"
                "r=urllib.request.Request(u,data=d,method='PATCH',headers={"
                "'Content-Type':'application/json','X-Admin-Secret':sys.argv[3]});"
                "urllib.request.urlopen(r).read()"
            ),
            f"{base}/api/prompts/{slug}",
            payload.decode("utf-8"),
            ADMIN_SECRET,
        ],
        capture_output=True,
        text=True,
        check=True,
    )


def main() -> int:
    server, base = start_server()
    results: list[tuple[str, bool, str]] = []
    try:
        seed(base, "e2e-review", FIXTURE_BODY, True)
        seed(base, "e2e-hidden", "hidden fixture body", False)

        with tempfile.TemporaryDirectory() as tmp:
            other_machine = Path(tmp)

            # PL-T-07 (bridge half): identical filled text from a different cwd.
            filled = run_client(
                base,
                "get",
                "e2e-review",
                "--var",
                "language=python",
                "--var",
                "focus=security",
                cwd=other_machine,
            )
            ok = filled.returncode == 0 and filled.stdout == EXPECTED_FILLED
            digest = hashlib.sha256(filled.stdout.encode("utf-8")).hexdigest()
            results.append(
                (
                    "PL-T-07 filled prompt from a second working directory matches byte for byte",
                    ok,
                    f"exit={filled.returncode} sha256={digest} stdout={filled.stdout!r}",
                )
            )

            # Missing variables must produce an error, not a template.
            missing = run_client(base, "get", "e2e-review", cwd=other_machine)
            ok = (
                missing.returncode == 5
                and "language" in missing.stderr
                and "focus" in missing.stderr
                and "{{" not in missing.stdout
            )
            results.append(
                (
                    "PL-T-02 missing variables are surfaced before injection",
                    ok,
                    f"exit={missing.returncode} stderr={missing.stderr.strip()!r}",
                )
            )

            # Unknown slug must never return an empty prompt.
            unknown = run_client(base, "get", "does-not-exist", cwd=other_machine)
            ok = unknown.returncode == 3 and "not found" in unknown.stderr.lower()
            results.append(
                (
                    "PL-T-01 unknown slug returns a clear error",
                    ok,
                    f"exit={unknown.returncode} stderr={unknown.stderr.strip()!r}",
                )
            )

            # PL-T-08: listing filter and hidden slug refusal.
            before = run_client(base, "list", cwd=other_machine)
            lines = [line.split("\t")[0] for line in before.stdout.splitlines()]
            ok = before.returncode == 0 and "e2e-review" in lines and "e2e-hidden" not in lines
            results.append(
                (
                    "PL-T-08 listing includes only exposed prompts",
                    ok,
                    f"exit={before.returncode} slugs={lines}",
                )
            )

            hidden = run_client(base, "get", "e2e-hidden", cwd=other_machine)
            ok = hidden.returncode == 4 and "not exposed" in hidden.stderr.lower()
            results.append(
                (
                    "PL-T-08 direct fetch of a non-exposed slug is refused",
                    ok,
                    f"exit={hidden.returncode} stderr={hidden.stderr.strip()!r}",
                )
            )

            set_exposed(base, "e2e-review", False)
            after = run_client(base, "list", cwd=other_machine)
            lines_after = [line.split("\t")[0] for line in after.stdout.splitlines()]
            ok = after.returncode == 0 and "e2e-review" not in lines_after
            results.append(
                (
                    "PL-T-08 toggling exposure off removes the slug from listing",
                    ok,
                    f"exit={after.returncode} slugs={lines_after}",
                )
            )

            toggled = run_client(base, "get", "e2e-review", cwd=other_machine)
            ok = toggled.returncode == 4 and "not exposed" in toggled.stderr.lower()
            results.append(
                (
                    "PL-T-08 toggling exposure off blocks direct fetch",
                    ok,
                    f"exit={toggled.returncode} stderr={toggled.stderr.strip()!r}",
                )
            )

            bad_server = ThreadingHTTPServer(("127.0.0.1", 0), BadEncodingHandler)
            threading.Thread(target=bad_server.serve_forever, daemon=True).start()
            bad_host, bad_port = bad_server.server_address[:2]
            bad = run_client(
                f"http://{bad_host}:{bad_port}",
                "get",
                "bad-encoding",
                cwd=other_machine,
            )
            ok = bad.returncode == 6 and "non-UTF-8" in bad.stderr
            results.append(
                (
                    "PL-T-01 non-UTF-8 API response keeps the exit-6 contract",
                    ok,
                    f"exit={bad.returncode} stderr={bad.stderr.strip()!r}",
                )
            )
            bad_server.shutdown()
            bad_server.server_close()
    finally:
        stop_server(server)

    passed = sum(1 for _, ok, _ in results if ok)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = [
        "# Prompt bridge E2E report",
        "",
        f"Generated: {now}",
        "",
        f"Result: {passed}/{len(results)} checks passed",
        "",
        "| Ticket | Check | Result | Evidence |",
        "|---|---|---|---|",
    ]
    for check, ok, evidence in results:
        lines.append(
            f"| {check.split()[0]} | {check.split(' ', 1)[1]} | "
            f"{'PASS' if ok else 'FAIL'} | `{evidence.replace(chr(10), ' ')}` |"
        )
    lines += [
        "",
        "## Scope",
        "",
        "- Mock server implements the public read contract from Vela #1199 in memory.",
        "- The helper runs from a temporary directory to simulate a second machine.",
        "- Real Expo offline creation and a physical second device are NOT covered: "
        "the server map (Vela #1199) and Expo client map (Vela #1200) are still open.",
        "- The body above is a fabricated test fixture, not a saved prompt. "
        "No real prompt text is stored in this repository.",
        "",
        "## Reproduce",
        "",
        "```bash",
        "python3 docs/wayfinder/15/e2e/test_bridge.py",
        "```",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"E2E: {passed}/{len(results)} passed. Report: {REPORT}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
