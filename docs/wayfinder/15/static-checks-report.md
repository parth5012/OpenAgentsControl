# Prompt bridge static checks

Generated: 2026-12-05T19:42:53+00:00

Result: 8/8 checks passed

| Check | Result | Evidence |
|---|---|---|
| .opencode/command/prompt.md structure | PASS | `frontmatter present` |
| .opencode/command/prompt-task.md structure | PASS | `frontmatter present` |
| .opencode/command/prompt-thread.md structure | PASS | `frontmatter present` |
| scripts/prompt_library/client.py syntax | PASS | `py_compile clean` |
| docs/wayfinder/15/e2e/mock_prompt_api.py syntax | PASS | `py_compile clean` |
| docs/wayfinder/15/e2e/test_bridge.py syntax | PASS | `py_compile clean` |
| docs/wayfinder/15/e2e/check_static.py syntax | PASS | `py_compile clean` |
| prompt body audit (rg) | PASS | `4 fixture references, all in test files or report` |

The rg audit checks that the fabricated E2E fixture body appears only inside docs/wayfinder/15/e2e/ and its report. No real prompt text is copied into the repository.

## Reproduce

```bash
python3 docs/wayfinder/15/e2e/check_static.py
```
