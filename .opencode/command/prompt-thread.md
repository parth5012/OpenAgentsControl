---
description: "Launch a worktree-isolated T3 Code thread using a filled saved prompt as the brief"
---

# Launch a Thread from a Saved Prompt

Fill a prompt from the shared library and pass it as the first message of a new worktree-isolated T3 Code thread.

## Usage

```
/prompt-thread <slug> [key=value ...] [--base=<ref>] [--branch=<name>] [--agent=<providerInstanceId>] [--model=<modelId>] [--option.<id>=<value>]
```

## Arguments

- `$ARGUMENTS`: First token is the slug. `key=value` tokens fill `{{variables}}`.
- `--base`: Worktree base ref. Default `origin/main`. Use a local base with `--no-remote-base` when the work depends on unpublished commits.
- `--branch`: New branch name. Default `wf/prompt-<slug>-<timestamp>`.
- `--agent`, `--model`, `--option.<id>`: Settings -> T3 orchestration controls, resolved through capabilities.

## Examples

```
/prompt-thread strict-code-review
/prompt-thread review-diff language=python --branch wf/review-python-01
/prompt-thread implement-plan --base origin/main --model=claude-sonnet-4-5
```

## Instructions for Agent

1. **Fill the prompt.** Run the same helper as `/prompt`:

   ```
   python3 scripts/prompt_library/client.py get <slug> [--var key=value ...]
   ```

   Strip all `--flag=value` controls before building `--var`. Apply the same error and missing-variable rules as `/prompt`. Never launch a thread with raw placeholders.

2. **Resolve model choice (only when requested).** If `--agent`, `--model` or `--option.*` was supplied, call `orchestrator_capabilities` first and map values to `modelSelection.provider` / `modelSelection.instanceId` / `modelSelection.model` / `modelSelection.options` exactly as reported. If a requested id is not present, report the available choices and stop. Never substitute a different provider. If no controls were supplied, omit `modelSelection` to inherit this thread's model.

3. **Launch the thread.** Call `t3_thread_launch` with:

   - `title`: `Saved prompt: <slug>`
   - `message`: the filled prompt text
   - `workspaceStrategy`: `{"type": "worktree", "baseRef": "<base>", "startFromOrigin": true, "branch": "<branch>"}`
   - Set `startFromOrigin: false` only when `--no-remote-base` was passed and the base is a local branch with unpublished commits.
   - `modelSelection`: only from step 2

   Do not create the worktree with `git worktree add` or any shell checkout. The tool owns the workspace.

4. **Report the thread.** Show the thread `link`, `threadId`, `status` and chosen base and branch. Follow the thread with `t3_thread_read`; do not poll with sleeps or shell loops.

## Invariants

- Worktree isolation is always `workspaceStrategy.type = "worktree"`.
- No checkout is created in the shell.
- No provider or model switch without an explicit user request.

## Context Files

@references/prompt-library-t3.md
@.opencode/command/prompt.md
