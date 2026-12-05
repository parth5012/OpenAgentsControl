# Prompt bridge E2E report

Generated: 2026-12-05T19:42:43+00:00

Result: 8/8 checks passed

| Ticket | Check | Result | Evidence |
|---|---|---|---|
| PL-T-07 | filled prompt from a second working directory matches byte for byte | PASS | `exit=0 sha256=cc17c90fe6143e0543e09acc1320f20aa804b87dbc650b019997929f2591b1b7 stdout='BEGIN TEST PROMPT BODY\nReview python using security.\nEND TEST PROMPT BODY'` |
| PL-T-02 | missing variables are surfaced before injection | PASS | `exit=5 stderr="ERROR: Missing variables for 'e2e-review': language, focus. Ask the user, then re-run with --var key=value."` |
| PL-T-01 | unknown slug returns a clear error | PASS | `exit=3 stderr='ERROR: Prompt not found (404). Check the slug.'` |
| PL-T-08 | listing includes only exposed prompts | PASS | `exit=0 slugs=['e2e-review']` |
| PL-T-08 | direct fetch of a non-exposed slug is refused | PASS | `exit=4 stderr="ERROR: Prompt 'e2e-hidden' is not exposed as a T3/OpenCode command. Enable it in Settings -> T3."` |
| PL-T-08 | toggling exposure off removes the slug from listing | PASS | `exit=0 slugs=[]` |
| PL-T-08 | toggling exposure off blocks direct fetch | PASS | `exit=4 stderr="ERROR: Prompt 'e2e-review' is not exposed as a T3/OpenCode command. Enable it in Settings -> T3."` |
| PL-T-01 | non-UTF-8 API response keeps the exit-6 contract | PASS | `exit=6 stderr="ERROR: Prompt API returned non-UTF-8 content: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte"` |

## Scope

- Mock server implements the public read contract from Vela #1199 in memory.
- The helper runs from a temporary directory to simulate a second machine.
- Real Expo offline creation and a physical second device are NOT covered: the server map (Vela #1199) and Expo client map (Vela #1200) are still open.
- The body above is a fabricated test fixture, not a saved prompt. No real prompt text is stored in this repository.

## Reproduce

```bash
python3 docs/wayfinder/15/e2e/test_bridge.py
```
