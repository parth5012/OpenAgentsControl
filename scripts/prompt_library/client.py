#!/usr/bin/env python3
"""Fetch and fill saved prompts for the T3/OpenCode bridge.

The public prompt API is the source of truth. No prompt body is stored in this
repository. Used by .opencode/command/prompt.md, /prompt-task and /prompt-thread.

Configuration:
    PROMPT_LIBRARY_API_BASE=https://your-vela-backend.example.com

Exit codes:
    0  success
    2  configuration error (base URL missing)
    3  prompt not found
    4  prompt exists but is not exposed as a T3/OpenCode command
    5  variables are missing or placeholders could not be filled
    6  API, network, or protocol error
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

VARIABLE_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


class BridgeError(Exception):
    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code


def resolve_base_url(explicit: str | None) -> str:
    base = explicit or os.environ.get("PROMPT_LIBRARY_API_BASE", "")
    base = base.strip().rstrip("/")
    if not base:
        raise BridgeError(
            2,
            "PROMPT_LIBRARY_API_BASE is not set. Set it to the public prompt API "
            "base URL (see references/prompt-library-t3.md).",
        )
    if not urllib.parse.urlparse(base).scheme.startswith("http"):
        raise BridgeError(2, "PROMPT_LIBRARY_API_BASE must be an http(s) URL.")
    return base


def request_json(url: str, timeout: float) -> object:
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise BridgeError(3, "Prompt not found (404). Check the slug.") from exc
        raise BridgeError(6, f"Prompt API returned HTTP {exc.code}.") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise BridgeError(6, f"Prompt API unreachable: {exc}") from exc
    except UnicodeDecodeError as exc:
        raise BridgeError(6, f"Prompt API returned non-UTF-8 content: {exc}") from exc
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise BridgeError(6, "Prompt API returned invalid JSON.") from exc


def get_prompt(base: str, slug: str, timeout: float) -> dict:
    if not slug or not SLUG_RE.fullmatch(slug):
        raise BridgeError(3, "Invalid slug. Use the exact slug from the library.")
    url = f"{base}/api/prompts/{urllib.parse.quote(slug, safe='')}"
    payload = request_json(url, timeout)
    if not isinstance(payload, dict):
        raise BridgeError(6, "Prompt API detail response must be a JSON object.")
    if payload.get("expose_as_command") is not True:
        raise BridgeError(
            4,
            f"Prompt '{slug}' is not exposed as a T3/OpenCode command. "
            "Enable it in Settings -> T3.",
        )
    body = payload.get("body")
    if not isinstance(body, str) or not body:
        raise BridgeError(6, f"Prompt '{slug}' has no body text.")
    return payload


def fill_body(body: str, assignments: list[str], slug: str) -> str:
    values: dict[str, str] = {}
    for assignment in assignments:
        if "=" not in assignment:
            raise BridgeError(
                5,
                f"Invalid variable assignment '{assignment}'. Use key=value.",
            )
        key, value = assignment.split("=", 1)
        key = key.strip()
        if not KEY_RE.fullmatch(key):
            raise BridgeError(5, f"Invalid variable name '{key}'.")
        values[key] = value

    placeholders = list(dict.fromkeys(VARIABLE_RE.findall(body)))
    missing = [name for name in placeholders if name not in values]
    if missing:
        raise BridgeError(
            5,
            f"Missing variables for '{slug}': {', '.join(missing)}. "
            "Ask the user, then re-run with --var key=value.",
        )

    filled = VARIABLE_RE.sub(lambda match: values[match.group(1)], body)
    leftover = VARIABLE_RE.findall(filled)
    if leftover:
        raise BridgeError(
            5,
            f"Unfilled placeholders remain: {', '.join(dict.fromkeys(leftover))}.",
        )
    return filled


def list_prompts(base: str, limit: int, timeout: float) -> list[dict]:
    url = f"{base}/api/prompts?limit={limit}"
    payload = request_json(url, timeout)
    if isinstance(payload, dict):
        items = payload.get("items", [])
    elif isinstance(payload, list):
        items = payload
    else:
        raise BridgeError(6, "Prompt API list response must be an array or object.")
    if not isinstance(items, list):
        raise BridgeError(6, "Prompt API list 'items' must be an array.")

    exposed = [
        item for item in items if isinstance(item, dict) and item.get("expose_as_command") is True
    ]
    exposed.sort(key=lambda item: str(item.get("slug", "")))
    return exposed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--api-base", help="Override PROMPT_LIBRARY_API_BASE")
    parser.add_argument("--timeout", type=float, default=5.0, help="HTTP timeout seconds")
    sub = parser.add_subparsers(dest="command", required=True)

    get = sub.add_parser("get", help="Fetch, validate and fill one prompt")
    get.add_argument("slug")
    get.add_argument("--var", action="append", default=[], metavar="key=value")

    listing = sub.add_parser("list", help="List only exposed prompts")
    listing.add_argument("--limit", type=positive_int, default=100)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        base = resolve_base_url(args.api_base)
        if args.command == "get":
            prompt = get_prompt(base, args.slug, args.timeout)
            sys.stdout.write(fill_body(prompt["body"], args.var, args.slug))
            return 0
        for prompt in list_prompts(base, args.limit, args.timeout):
            print(f"{prompt.get('slug') or ''}\t{prompt.get('title') or ''}")
        return 0
    except BridgeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return exc.code


if __name__ == "__main__":
    raise SystemExit(main())
