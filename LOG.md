# Project Iteration Log

## Iteration 1 - Plugin Cleanup & OpenCode V2 Migration
- **Status**: Done
- **Timestamp**: 2026-10-15
- **Changes**:
  - Removed `task-timing.ts`, `TASK_TIMING_README.md`, and `claude-mem.js`.
  - Removed `<claude-mem-context>` block from `.opencode/AGENTS.md`.
  - Migrated `graphify.js` to V2 `Plugin.define` with `execute.before` hook.
  - Migrated `open-code-review.ts` to V2 `Plugin.define` with `ocr_review` / `ocr_health` tools and safe command registration.
  - Migrated `coder-verification/index.ts` to V2 `Plugin.define` with tool hooks.
  - Migrated `agent-validator.ts` into `.opencode/plugins/agent-validator.ts` with all 8 diagnostic tools registered via `ctx.tool.transform`.
  - Migrated `notify.ts` into `.opencode/plugins/notify.ts` with V2 `Plugin.define`.
  - Removed stale V1 files from `.opencode/plugin/`.
  - Updated `.opencode/opencode.json` configuration key from `"plugin"` to `"plugins"` with all 5 active plugins.
- **Verification**:
  - Validated plugin imports and definitions via Bun test suite.
  - Verified mock execution of `setup(ctx)` across all 5 plugins registering 10 tools and all lifecycle hooks.

## Iteration 2 - T3 MCP orchestration rules in global AGENTS.md
- **Status**: Done
- **Timestamp**: 2026-11-17
- **Changes**:
  - Rewrote the `No Blocking Polling Loops` guardrail to require T3 MCP wait services (`watch_pull_request`, `t3_background_wait`) and forbid RLS wait services (Anti-Gravity, Open Code), `sleep`, `gh --watch`, Monitor, and ScheduleWakeup.
  - Added a mandatory `T3 MCP — Mandatory for Orchestration & Waiting` section covering `delegate_task`, `orchestrator_capabilities`, `t3_thread_launch`, PR waiting, background/tool-call waiting, `schedule_task`, no RLS fallback, and no mixed orchestration.
  - Scoped OpenCode inbuilt `subagent` use to simple in-process helper work; T3 MCP is the only orchestration provider.
  - Copied the updated file to `personal-skills/AGENTS.md` as a personal backup.
- **Verification**: `git diff --check` clean; `cmp` confirmed the global file and personal-skills copy are byte-identical.

## 2026-12-05 — Prompt Library T3/OpenCode bridge moved here
- **Status**: Done
- **Changes**: Added `.opencode/command/prompt.md`, `prompt-task.md`, `prompt-thread.md`, `scripts/prompt_library/client.py`, `references/prompt-library-t3.md`, and E2E/static checks under `docs/wayfinder/15/`. Original AI-OS PR #16 was closed unmerged.
- **Verification**: `python3 docs/wayfinder/15/e2e/test_bridge.py` E2E 8/8; `python3 docs/wayfinder/15/e2e/check_static.py` 8/8 in this repo.
- **Not committed**: existing `.opencode/AGENTS.md` and `.opencode/plugins/open-code-review.ts` changes were left untouched.
