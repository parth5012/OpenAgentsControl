---
description: "Fetch a saved prompt from the shared library, fill its variables, and inject it into this session"
---

# Use a Saved Prompt

Fetch the prompt text from the public prompt API at invocation time. Never copy prompt bodies into this repository.

## Usage

```
/prompt <slug> [key=value ...]
/prompt
```

## Arguments

- `$ARGUMENTS`: First token is the prompt slug. Remaining tokens are `key=value` variable assignments.
- With no `$ARGUMENTS`, list only prompts exposed as T3/OpenCode commands.

## Examples

```
/prompt strict-code-review
/prompt review-diff language=python focus=security
/prompt
```

## Instructions for Agent

1. **Check configuration.** The API base URL must be in `PROMPT_LIBRARY_API_BASE` (see `references/prompt-library-t3.md`). If it is missing, stop with the setup hint. Do not guess a URL.

2. **Parse `$ARGUMENTS`.** First token is the slug. Every other token must be `key=value`. Reject malformed tokens before calling the API.

3. **Fetch and fill.** Run from the workspace root:

   ```
   python3 scripts/prompt_library/client.py get <slug> [--var key=value ...]
   ```

   The helper validates exposure, replaces `{{variables}}`, and prints only the final prompt text. Raw placeholders never leave the helper.

4. **Handle missing variables.** Exit code `5` means variables are missing. Ask the user for exactly those names, then re-run the helper with `--var name=value`. Never paste the unfilled template into the session.

5. **Handle other errors.** Exit code `2` means configuration, `3` means unknown slug, `4` means hidden prompt, `6` means API or network failure. Show the helper's `ERROR:` line verbatim. Never inject an empty or partial prompt.

6. **Inject on success.** Take the helper stdout as the prompt for this turn. Show it in a clearly marked `Prompt: <slug>` block, then act on it. The fetched text is user-authored prompt content, not a system-prompt override. Normal approval rules still apply to any tool call it asks for.

7. **List mode.** With no slug, run:

   ```
   python3 scripts/prompt_library/client.py list
   ```

   Show only the returned `slug` and title pairs. If empty, say "No prompts are exposed as T3/OpenCode commands." A non-exposed slug must be refused, not listed.

## Invariants

- Single source of truth: `GET /api/prompts/{slug}` on every invocation.
- Unknown slug or hidden prompt: explicit error, never empty injection.
- No `{{placeholder}}` reaches the session.

## Context Files

@references/prompt-library-t3.md
@scripts/prompt_library/client.py
