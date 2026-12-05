---
description: "Delegate a filled saved prompt to a T3 Code task with capability-checked agent and model selection"
---

# Delegate a Saved Prompt to a Task

Fill a prompt from the shared library and send it to `delegate_task`. Agent and model choices from Settings -> T3 must resolve through `orchestrator_capabilities` before the delegate is created.

## Usage

```
/prompt-task <slug> [key=value ...] [--agent=<providerInstanceId>] [--model=<modelId>] [--option.<id>=<value>] [--isolation=shared|worktree]
```

## Arguments

- `$ARGUMENTS`: First token is the slug. `key=value` tokens fill `{{variables}}`.
- `--agent`: Provider instance id reported by `orchestrator_capabilities`.
- `--model`: Model id from that same capability list.
- `--option.<id>`: Option value for `target.options`, keyed by the capability option id.
- `--isolation`: `shared` (default) or `worktree`. Never create a checkout in the shell.

## Examples

```
/prompt-task strict-code-review
/prompt-task review-diff language=python --model=claude-sonnet-4-5
/prompt-task triage-queue --agent=opencode --model=hy4-flash-free --isolation=worktree
```

## Instructions for Agent

1. **Fill the prompt.** Use the same helper as `/prompt`:

   ```
   python3 scripts/prompt_library/client.py get <slug> [--var key=value ...]
   ```

   Strip `--agent`, `--model`, `--option.*` and `--isolation` before building the `--var` list. Apply the same error and missing-variable rules as `/prompt`. Do not proceed with an unfilled template.

2. **Capabilities first, always.** Call the T3 Code tool `orchestrator_capabilities` before any delegation. Read `providers`, `models`, `options`, and `runtimeMode` from its result. If the tool is unavailable, report that and stop. Do not guess an id and do not switch to another orchestration provider.

3. **Resolve the target.** If no control flags were supplied, omit `target` so the child inherits this thread's provider and model. If flags were supplied, map them exactly as reported:

   - `--agent=<id>` -> `target.providerInstanceId=<id>`
   - `--model=<id>` -> `target.model=<id>`
   - `--option.<id>=<value>` -> `target.options["<id>"]=<value>`

   If any requested id is absent from the capability result, print the available providers and models and stop. Never silently substitute a different provider or model.

4. **Delegate.** Call `delegate_task` with:

   - `task`: the filled prompt text from step 1
   - `title`: `Saved prompt: <slug>`
   - `role`: `general`
   - `mode`: `async`
   - `clientRequestId`: a stable string, for example `prompt-task-<slug>-<utc-timestamp>`
   - `isolation`: from `--isolation`, default `shared`
   - `target`: only when step 3 produced values

5. **Report the receipt.** Show `taskId`, `clientRequestId`, `childThreadId`, `link` and status. If the result has a `next`, follow that instruction instead of polling with `task_status` or a shell loop. No checkout is created by this command.

## Invariants

- `orchestrator_capabilities` happens before `delegate_task`, every time.
- No second orchestration provider is used, even on failure.
- Task id and client request id are always shown to the user.

## Context Files

@references/prompt-library-t3.md
@.opencode/command/prompt.md
