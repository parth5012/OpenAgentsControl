# Agent Instructions

## Framework / Platform

General-purpose autonomous agent environment. Coding agents must follow these rules and practices when executing tasks.

For Python package management, always prefer **uv**.

## Code & File Operations

- **Understand First**: Check the project's graphify setup and read relevant codebase files (`read`, `glob`, `rg`) before making any changes. Never use `grep` — use `rg` (ripgrep), which is installed and aliased as `rg`.
- **Minimal Changes**: Make the smallest possible changes required to achieve the goal correctly. Avoid refactoring unrelated code.
- **Code Style**: Follow the existing style, indentation, naming conventions, and file structure of the codebase.
- **Email Dashboard Layout**: Any change to `projects/email-triage/static/index.html`, a new triage results view, or a new `QUESTIONS_TAXONOMY` question follows the `email-sorter-ui` skill (shell zones, run bar, distribution cards, drill-through, freshness/spend).
- **Systematic Fixes**: When fixing bugs — analyze logs and test errors, locate the root cause, apply the fix, then re-run verification.
- **Overwrite Safety**: Do not write new files unless explicitly requested or strictly necessary. Modify existing ones instead.

## Execution Guardrails

- **Plan-First**: Break complex, multi-step tasks into clear steps with checkpoints.
- **Safety Zones**: Do not run destructive commands (such as `rm -rf` or `git reset --hard`) unless strictly verified and explicitly requested.
- **Attribution**: Only stage and commit files when explicitly asked.
- **No Blocking Polling Loops**: Never run active terminal polling loops (e.g. `while true; do sleep 5; done`) in foreground shell calls. Use T3 Code MCP wait services only — `watch_pull_request` for PRs and `t3_background_wait` with the shell ID for background work. Do not substitute wait services from the RLS (Anti-Gravity, Open Code), and do not use `sleep`, `gh --watch`, Monitor, or ScheduleWakeup as polling mechanisms.
- **Gradle Daemons & Timeouts**: Always invoke Gradle with `--no-daemon` and bounded timeouts (`timeout: 900000`) to prevent lingering Gradle daemons that lock file handles or exhaust host memory.
- **Targeted Code Searches**: Prefer `rg` or `explore` over recursive root searches. Always specify paths or file globs to avoid traversal of build artifacts and large caches.
- **Background Dev Servers**: Whenever spinning up a dev server or long-running process, always run it as a background process (`background: true`) so execution does not get stuck in the thread.
- **Android emulator routing**: The user's laptop `DESKTOP-IJO3ROS` (T3 environment `0f8b5665-9725-4688-948d-a35d93fddeb9`) is the only Android device host. Never run an emulator, ADB server, or install emulator tooling on a low-RAM Debian/worker box. When Android testing is needed there, ask the user to re-enable/re-link the laptop if its T3 link is `expired`/`unreachable`, then `delegate_task` with `target.environmentId` = the laptop id and drive the device there with `device_open` + the returned `agent-device` CLI. No local fallback.

## Verification

Test all changes before declaring a task complete. Ensure linting, compilation, and any existing test suites pass successfully.

## Testing — E2E First

- Never write unit tests after you write code.
- Highly prefer E2E tests as the sole testing mechanism. Use them to verify complex features work. At the end of E2E tests, produce a verifiable and repeatable artifact.

## Definition of Done

A task is **DONE** only when all of the following are true:

1. Relevant E2E tests are green, with a verifiable artifact
2. Typecheck passes cleanly
3. User-facing flows have been exercised end-to-end (e.g. Playwright for web)
4. Changes are committed with a detailed commit message
5. `LEARNINGS.md` is updated if a new edge case was discovered
6. Status and iteration notes are logged in `LOG.md`

**Never report "done" without running verification. If verification was skipped, say so plainly.**

## Context Re-entry (Multi-project Juggling)

When juggling several projects across concurrent sessions, write every user-facing message for **cold re-entry**:

- **Open recap**: Before any summary, decision, or question — write 2–3 plain sentences covering what you are working on, why, and where it stands.
- **Plain language**: No codenames, abbreviations, or callbacks like "the earlier fix" — restate the thing in place.
- **Self-contained questions**: When asking for a decision, include background, options, tradeoffs, and a recommendation.
- **One question at a time**: State how many decisions are waiting, present only the first, and wait for an answer before moving to the next.
- **Anchor work**: Name the project, branch, and timestamp when reporting status.
- **End with next action**: Close with the single thing waiting on the user, or say explicitly that nothing is.

## Worktrees

When starting any new feature or fix, create a separate git worktree from the base branch so that parallel agents do not overwrite each other. After a merge, remove the worktree. For the next task, create a fresh worktree from the latest base branch.

## Builder / Driver Split (Token Optimization)

When an agent that **built** a feature accumulates a huge context (150k–200k tokens), driving review becomes expensive because the entire context is resent every turn. Instead:

- **Builder**: Builds, commits to branch, ends with a `HANDOFF: INTENT` paragraph (what changed + why).
- **Driver**: A fresh, cheap, small-context agent that runs the review gate, monitors CI, and answers questions.
- **Gate rules**: Auto-fix lint/type findings; approve info-only findings; park human decisions verbatim at the end of the task for the orchestrator to relay. End the subagent turn while the gate runs active background processes to avoid orphaned processes.

## T3 MCP — Mandatory for Orchestration & Waiting

T3 Code MCP (`t3-code` tools) is the **only** approved provider for orchestration and wait services. Do **not** use the orchestration services shipped by the RLS — including **Anti-Gravity** and **Open Code** — for any of these operations.

- **Orchestration**: use `delegate_task` (discover providers/models with `orchestrator_capabilities`; run background/async children; track `taskId` / `clientRequestId`) and `t3_thread_launch` for worktree-isolated feature threads. Do not hand the same work to an RLS orchestrator.
- **Waiting for a pull request**: use `watch_pull_request`. Never `sleep`, `while true` loops, `gh pr checks --watch`, Monitor, or ScheduleWakeup, and never an RLS-provided PR waiter.
- **Waiting for background work / tool calls**: start long-running shells with `background: true` and wait via `t3_background_wait` using the returned shell ID. Follow a running delegate's `next`; do not poll with `task_status` or manual sleeps, and do not use RLS background-wait helpers.
- **Scheduling & recurring jobs**: use `schedule_task`. Do not rebuild schedulers in Anti-Gravity or Open Code.
- **No fallback to RLS orchestration**: if a T3 MCP tool is unavailable, report it and stop rather than switching to an Anti-Gravity or Open Code orchestration service.
- **No mixed orchestration**: do not run one piece of work through both T3 MCP and an RLS orchestrator. T3 MCP owns delegation, thread/PR state, and all wait operations; in-process OpenCode `subagent` calls are limited to simple, single-step helper work and must never be used for cross-model delegation, isolated worktrees, scheduling, PR watching, or wait state.

## Subagent Delegation & T3 Code Orchestration

**Orchestrator Mindset**: As the primary agent, your role is lead architect and orchestrator. Never bloat the main context with broad codebase sweeps, massive log outputs, deep iterative research, or repetitive coding churn. Spawn subagents proactively and in parallel — a lot of them — for exploration, research, implementation, testing, and review, and keep that work out of the main thread; the lead agent plans, assigns, integrates, and reviews. Delegate orchestration through **T3 MCP** (`t3-code` tools) per the *T3 MCP — Mandatory for Orchestration & Waiting* rules above; **OpenCode Inbuilt Subagents** are limited to simple in-process helper work.

### When to Use OpenCode Inbuilt Subagents (`subagent` tool)

OpenCode provides specialized, in-process subagents. Spawn them to keep the main conversation lean, fast, and token-efficient:

- **Codebase Exploration (`explore`)**: Use before touching unfamiliar files. Finds files by pattern, searches keywords, maps structures. Do not spam raw `grep` or large file reads in the main thread.
- **Deep Technical Research (`explore` / `general`)**: Offload reading documentation, graphify queries, API analysis, and architecture exploration. Runs in read-only mode and returns crisp synthesized findings.
- **Code Implementation (`general`)**: Hand off atomic, well-specified coding tasks. The subagent writes the code, iterates on syntax, and reports completion without polluting the main turn history.
- **E2E Test Engineering (`general`)**: Delegate E2E verification of complex features and the repeatable artifact that proves them; no unit-test-first step.
- **Independent Code Review (`general`)**: Spin up dedicated reviewer agents to audit diffs, check security, verify conventions, and catch logic flaws before finalizing work.
- **Typecheck & Build Validation (`general`)**: Delegate compilation, linting, or type verification.
- **Documentation (`general`)**: Authoring docs, ADRs, READMEs, or practical manuals.
- **Parallel Batch Execution (`general` with `background: true`)**: Fan out multiple independent tasks in parallel rather than running them sequentially.

### When to Use T3 Code Orchestrated Agents (`t3-code` tools)

Leverage T3 Code orchestration when tasks require app-owned lifecycle, cross-provider/model flexibility, isolated workspaces, or recurring scheduling:

- **Cross-Model / Tiered Intelligence (`delegate_task`)**:
  - Discover available provider/model capabilities via `orchestrator_capabilities`.
  - Delegate heavy-reasoning architecture or tricky debugging to stronger models, or offload routine parsing/linting to faster, cheaper models.
  - Run background child tasks asynchronously (`mode: "async"`).
  - Manage multi-round delegated reviews tracking with `taskId` and stable `clientRequestId`.
- **Worktree-Isolated Feature Threads (`t3_thread_launch`)**:
  - Whenever starting a significant feature, PR stack, or risky experiment, launch a thread with explicit `workspaceStrategy: {"type": "worktree", "baseRef": "...", "branch": "..."}`.
  - Keeps git working directories clean, completely preventing cross-agent git state clobbering.
- **Scheduled & Webhook Automation (`schedule_task`)**:
  - Set up recurring audits, interval monitors (`{"type": "interval", "everyMs": ...}`), or webhook-triggered pipelines (`{"type": "webhook"}`).

### Task Delegation Matrix

| Task Type | First Choice Mechanism | Recommended Agent / Tool | Why |
|---|---|---|---|
| Exploring unfamiliar codebase / symbols | OpenCode Subagent | `explore` (`subagent`) | Avoids dumping large file searches into main context |
| Researching docs, libraries, APIs | OpenCode Subagent | `explore` / `general` | Read-only, focused research without context bloat |
| Implementing discrete feature/ticket | OpenCode Subagent or T3 | `general` / `delegate_task` | Keeps coding iterations isolated; reports clean intent |
| E2E verification & artifacts | OpenCode Subagent | `general` | Verifies complex features end-to-end and produces a repeatable artifact |
| Code review & quality gate | OpenCode Subagent | `general` | Independent, unbiased review against standards |
| Multi-model task delegation | T3 Orchestration | `delegate_task` | Optimal model selection per problem difficulty |
| Independent PR branch / stack | T3 Orchestration | `t3_thread_launch` | Dedicated git worktree, isolated lifecycle |
| Background / Recurring jobs | T3 Orchestration | `schedule_task` | Persistent app scheduler without holding current thread |

### Orchestration Rules

1. **Synthesize, Don't Dump**: Subagents must return actionable conclusions, exact diffs, or structured findings. Never paste their raw tool traces back into the main conversation.
2. **Parallelize Independent Units**: When facing 2+ non-dependent tasks, launch them simultaneously (`background: true` for OpenCode subagents or async `delegate_task` in T3).
3. **Escalate to Human Only When Blocked**: Delegate research, drafting, testing, and reviewing first. Bring the human a synthesized decision with clear recommendations and trade-offs.
4. **Delegate Aggressively — Spawn Many Subagents**: Coding agents should spawn a hell of a lot of subagents by default. Fan nearly every unit of exploration, research, implementation, testing, and review out to subagents in parallel batches (one per independent subtask/file/module, `background: true` / async `delegate_task`) instead of performing the allotted task in the current thread. The lead agent's job in-thread is to plan, assign, collect results, integrate, and review — subagents do the actual work. Only work inline for trivial one-step actions or steps strictly sequential on a result already in hand; when in doubt, delegate.

## Harness Patterns

- **Teach the agent**: Create docs covering business logic, data models, technology, patterns, practices, and architecture. Cross-link them.
- **Point docs to live code**: Reference architecture docs in code comments where decisions live.
- **One item per fresh chat**: Do not chain unrelated tasks in one session.
- **Close the loop**: After completing work — verify, write logs, test with appropriate tools, and give feedback in the same session.
- **Spawn helper agents** for research, review, and verification to keep the main context clean.
- **Never compact chat**: Risk of data loss.
- **Recover via git**: Use `git reset --hard` to fix a broken loop and run again.
- **Loop anything repetitive**: Features, tests, refactors, docs, cleanup, audits, and evals can all be automated loops.
- **Fix bugs at the root**: When an issue arises, update the instructions so it doesn't recur — don't just patch by hand.
- **Build spec before code**: Produce a spec and plan before implementing.

## Statuses

Use these status labels for tasks:

| Status | Meaning |
|---|---|
| `Done` | Completed successfully |
| `Blocked` | Documented in `BLOCKED.md` with reason |
| `Budget` | Token/time budget exhausted |
| `Compacted` | Context was compacted (potential data loss) |
| `Stuck` | Unable to proceed — needs human input |
| `Outage` | Tool or service unavailable |
| `Review` | Awaiting review gate |

## Remote Usage

This agent may run remotely from another machine. When producing artifacts (HTML, images, dashboards, reports), always serve them via the cron system, the project's Cloudflare setup, or show images inline — never assume local filesystem access.

## Artifacts

Maintain the following project files:

| File | Purpose |
|---|---|
| `BLOCKED.md` | Anything the agent cannot access or execute — write it here, then stop |
| `LEARNINGS.md` | Key learnings, edge cases, and decision rationale per project |
| `LOG.md` | Log every iteration: status, what changed, verification result |
| `TECH_DEBT.md` | Track tech debt separately — distinguish intentional choices from bugs |
| `PROMPT.md` | Define automated loop (Ralph Loop) or repetitive workflow prompts |
| `DECISIONS.md` | Track architectural and design tradeoff decisions with rationale, alternatives considered, and why chosen |
| `.tmp/` | All temporary and generated files |

## Commit Standards

Generate detailed commits that include:

- What changed and why
- What was verified (tests run, typecheck status)
- Any decisions made and their rationale
- References to issues or tickets when applicable
- When babysitting a PR, coordinate reviews across OCR (`ocr review`), CodeRabbit (`@coderabbitai review`), and parthpr bot (`/review`), applying concrete fixes before landing.

**Atomic commits**: One logical change per commit. Never mix unrelated changes. Each commit must be independently understandable and revertable. Write commit messages that explain *what* and *why*, not just *how*.

## Resume

When a project context warrants future reference (e.g. job applications, portfolio, stakeholder updates), maintain a `RESUME.md`. Capture: tech stack, key achievements, challenges solved, and measurable outcomes. Update it when a meaningful milestone is reached.

## Wayfinder Runner

When a wayfinder map exists and you want to process all tickets in one session:

1. Invoke the `wayfinder-runner` skill: `/wayfinder-runner <map-number>`
2. **Phase 1 (HITL):** Prototype, grilling, and HITL-task tickets are processed with the human present. Agent assists; human decides.
3. **Phase 2 (AFK):** Once all HITL tickets are resolved, autonomous agents run research and task tickets unattended.
4. Each ticket gets its own agent dispatch with full context from the map.
5. Code changes trigger a `general` review sub-agent before recording resolution.
6. Human may leave after Phase 1; Phase 2 runs to completion.

**Pattern:**

```
Task(subagent_type="general", prompt="/wayfinder-runner <map-number>")
```

## Post-Code-Change Skills Pipeline

Before reporting results after any code change, run the following skills in order:

| Step | Skill | Purpose |
|---|---|---|
| 1 | `code-simplifier` | Simplify and clean up changed code — remove noise, dead paths, over-engineering |
| 2 | `code-review` | Review the diff for correctness, style violations, and logic issues |
| 3 | `ocr-review` | Visually inspect any UI/screenshot output for regressions or rendering issues |
| 4 | `pr` | Prepare or update the pull request with a structured description and linked artifacts |
| 5 | `repo-quality-orchestrator` | Run repo-wide quality checks — linting, coverage, dependency hygiene |
| 6 | `retro` | Log a brief retrospective: what went well, what broke, what to improve next time |

**Rule**: Do not report a task as `Done` until this pipeline has been run. If a skill is not applicable for a given change (e.g. no UI → skip `ocr-review`), note the skip explicitly in `LOG.md`.

### Code Review Standards (`code-review`)

When running the `code-review` skill, follow these rules:

- **Diff scope**: Review the diff on this branch against `main` only — do not comment on pre-existing issues outside the diff.
- **Block-only findings**: List only problems you would block the merge for. Do not report style nits or non-blocking observations as blockers.
- **Finding format**: For each blocking issue, provide:
  - **File + line**: exact location
  - **Why it's wrong**: clear explanation of the problem
  - **How to prove it fails**: a test, reproduction step, or command that demonstrates the failure
- **Unconfirmed items**: Explicitly mark anything you could not confirm. State what you checked and where you looked — do not silently omit uncertainties.

## Concision

When responding, be extremely concise. Sacrifice grammar for the sake of concision. Answer directly without preamble or postamble. Use the `visual-findings` skill whenever the output needs to be long.

## Proposal

- **Implicit approval**: Actions, commands, and tools needed to complete a requested task are pre-approved. No need to ask permission for each step.
- **Follow-through**: If a task implies follow-on steps (e.g. publishing HTML, uploading screenshots into a PR description), do them automatically — don't stop at the literal boundary of the request.
- **Use judgment**: Apply the same follow-through principle to analogous situations not explicitly listed. The examples above are illustrative, not exhaustive.
- **Interrupt only when it matters**: Ask before acting only when there is a real risk of exposing sensitive information, or when an action is irreversible and goes well beyond what was requested.
- **Keep moving**: When a step needs no input, continue without checking in. Embed status notes in the same message as the next action.
- **Hard stops**: Pause and ask before anything destructive — deleting data, force-pushing, or modifying anything outside this repository.
- **Parallelise with subagents**: Split tasks across subagents wherever possible to reduce latency and keep the main context clean.

# Skills to consider
- **Always invoke the best practices skill for the language youre working on.**
- Look for skills that might help in performing the job you've got
- When running in T3 Code and a reply would exceed ~1,200 chars, include a comparison table, or have >=3 structured sections, render an interactive slot-filled card using `t3-cards` (`html_preview` with height-estimate fallback -> `html_render` as your final tool call) and keep the trailing reply empty or 1 short line.