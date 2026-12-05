# Prompt Library: T3 / OpenCode bridge

This file is the operating reference for `/prompt`, `/prompt-task` and `/prompt-thread`. The prompt API is the only source of prompt text. Nothing here stores a prompt body.

## Configuration

Set the public API base URL in the environment of the machine running OpenCode or T3 Code:

```bash
export PROMPT_LIBRARY_API_BASE=https://your-vela-backend.example.com
```

The base must expose these public, unauthenticated endpoints from the Prompt Library Server map (Vela #1199):

| Endpoint | Used by |
|---|---|
| `GET /api/prompts?limit=<n>` | `/prompt` with no slug |
| `GET /api/prompts/{slug}` | all three commands |

The detail response must include `slug`, `title`, `body` and `expose_as_command`. `{{variables}}` in `body` are filled from `key=value` arguments.

`scripts/prompt_library/client.py --api-base=<url>` overrides the environment for one call. It is for testing only.

## Commands

| Command | What it does |
|---|---|
| `/prompt <slug> [key=value ...]` | Fetches the prompt, fills variables, injects the text into this session. |
| `/prompt` | Lists only prompts with `expose_as_command = true`. |
| `/prompt-task <slug> [key=value ...]` | Fills the prompt, then calls `delegate_task` after `orchestrator_capabilities`. |
| `/prompt-thread <slug> [key=value ...]` | Fills the prompt, then calls `t3_thread_launch` with `workspaceStrategy.type = "worktree"`. |

Missing variables are asked back to the user. The command re-runs the helper with `--var name=value`. Raw `{{placeholder}}` text is never injected. An unknown slug, a hidden prompt or an unreachable API produces an explicit error instead of an empty injection.

## Settings -> T3 to tool arguments

The Settings -> T3 tab in the Expo (Vela #1200) and web (cron-system #3) clients controls these fields. They are passed as command flags, not read from a local prompt copy.

| Settings -> T3 field | Command flag | Tool argument |
|---|---|---|
| Code agent / provider | `--agent=<providerInstanceId>` | `target.providerInstanceId` for `delegate_task`, `modelSelection.instanceId` for `t3_thread_launch` |
| Model | `--model=<modelId>` | `target.model`, `modelSelection.model` |
| Agent option | `--option.<id>=<value>` | `target.options[id]`, `modelSelection.options[id]` |
| Delegate to T3 task | `/prompt-task` | `delegate_task` (async, `clientRequestId` recorded in reply) |
| Launch thread | `/prompt-thread` | `t3_thread_launch` (`workspaceStrategy.type = "worktree"`) |
| Expose as T3/OpenCode command | toggle on prompt detail | `expose_as_command` on the prompt record, read by `GET /api/prompts/{slug}` |

### Capability-first rule

1. Call `orchestrator_capabilities` before `delegate_task`, and before `t3_thread_launch` whenever a model was chosen.
2. Use only the `providerInstanceId`, `model` and `option` ids it reports.
3. If no choice was supplied, omit `target` / `modelSelection` and inherit the current thread.
4. If a requested id is missing, print the available providers and models and stop.
5. Never switch providers on failure. Never fall back to another orchestration service. A missing tool is reported, not substituted.

## Exit codes from the helper

| Code | Meaning | Agent action |
|---|---|---|
| 0 | Success | Use stdout as the prompt text |
| 2 | Base URL missing or invalid | Ask user to set `PROMPT_LIBRARY_API_BASE` |
| 3 | Unknown slug | Show the error, list exposed slugs if asked |
| 4 | Prompt not exposed | Tell user to enable it in Settings -> T3 |
| 5 | Missing variables | Ask for the named variables, re-run |
| 6 | API / network / JSON error | Show the error, do not inject |

## Invariants

- Single source of truth: every invocation fetches `GET /api/prompts/{slug}`.
- No second copy of prompt text in `.opencode/command/`, `.agents/skills/` or `prompts/`.
- Only exposed prompts are listed or fetched by these commands.
- No provider switch without an explicit user request.
- Cross-device availability target: under 2 seconds from save to `/prompt` visibility, assuming the public API is reachable.

## Troubleshooting

| Symptom | Check |
|---|---|
| `PROMPT_LIBRARY_API_BASE is not set` | Export the variable in the shell that starts OpenCode/T3 Code. |
| `Prompt not found (404)` | Slug spelling, or prompt was soft-deleted. |
| `not exposed as a T3/OpenCode command` | Toggle the flag in Settings -> T3 on the client that edited it. |
| `Missing variables` | Pass every listed name as `key=value`. |
| `Prompt API unreachable` | Check the backend URL and network from this machine. |

## Related

- Server contract: `parth5012/Vela#1199`
- Expo client and Settings -> T3: `parth5012/Vela#1200`
- Web client and Settings -> T3 parity: `parth5012/cron-system#3`
- Bridge map: `parth5012/AI-OS#15`
