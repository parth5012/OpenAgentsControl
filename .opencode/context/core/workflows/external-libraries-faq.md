<!-- Context: workflows/external-libraries-faq | Priority: medium | Version: 1.0 | Updated: 2026-02-05 -->
# External Libraries: FAQ

**Purpose**: Troubleshooting and common questions about general

---

## When exactly should I use general?

**ALWAYS when working with external packages.**

**Triggers:**
- User mentions library
- `import`/`require` statements
- package.json deps
- Build errors
- First-time setup
- Version upgrades

**Rule**: If it's not in `.opencode/context/`, use general.

---

## What if I already know the library?

**DON'T rely on training data - it's outdated.**

Example: You think "I know Next.js, I'll use pages/"  
Reality: Next.js 15 uses app/  
Result: Broken code ❌

**Always fetch current docs, even if you "know" the library.**

---

## How do I know if something is external?

**External:** npm/pip/gem/cargo packages | Third-party frameworks | ORMs | Auth libraries | UI libraries

**NOT external:** Your project's code | Project utilities | Internal modules

**Check:** Is it in `package.json` dependencies? → External → Use general

---

## Can I use both explore and general?

**YES! Use both for most features.**

```javascript
// 1. explore: Project standards
task(subagent_type="explore", ...)

// 2. general: Library docs  
task(subagent_type="general", ...)

// 3. Combine: Implement using both
```

---

## What if general doesn't have the library?

general has two sources:
1. **Context7 API** (primary): 50+ popular libraries
2. **Official docs** (fallback): Any library with public docs

If library not in Context7: Auto-fallback to official docs via webfetch.

---

## How do I write a good general prompt?

**Template:**
```javascript
task(
  subagent_type="general",
  description="Fetch [Library] docs for [specific topic]",
  prompt="Fetch current documentation for [Library]: [specific question]
  
  Focus on:
  - [What you need - be specific]
  - [Related features/APIs]
  
  Context: [What you're building]"
)
```

**Good:** ✅ Specific | ✅ Focused (3-5 things) | ✅ Contextual
**Bad:** ❌ Vague | ❌ Too broad | ❌ No context

---

## What if I get an error after using general?

**Process:**
1. Read error message carefully
2. general again with specific error:
```javascript
task(
  subagent_type="general",
  description="Fetch docs for error resolution",
  prompt="Fetch [Library] docs: [error message]
  Error: [paste actual error]
  Focus on: Common causes | Solutions"
)
```
3. Check install scripts (maybe setup incomplete)
4. Verify versions (package.json vs docs)

---

## Do I need approval to use general?

**NO - general is read-only, no approval required.**

**Approval required:** ❌ Write code | ❌ Run commands | ❌ Install packages
**No approval:** ✅ explore | ✅ general | ✅ Read files

---

## explore vs general?

| Aspect | explore | general |
|--------|--------------|---------------|
| **Searches** | Internal project files | External documentation |
| **Location** | `.opencode/context/` | Internet (Context7, docs) |
| **Returns** | Project standards | Library APIs |
| **Use for** | "How we do things here" | "How this library works" |
| **Speed** | Fast (local) | Slower (network) |

**Use both together for best results.**

---

## Quick Checklist

Before implementing with external libraries:

- [ ] Used explore for project standards?
- [ ] Checked for install scripts first?
- [ ] Used general for EACH external library?
- [ ] Asked for installation steps?
- [ ] Asked for current API patterns?
- [ ] Read returned docs before coding?

**All checked? → You're doing it right! ✅**

---

## Supported Libraries

**See**: `.opencode/skills/context7/library-registry.md`

**Categories:** Database/ORM | Auth | Frontend | Infrastructure | UI | State | Validation | Testing

Not listed? general can still fetch from official docs.

---

## Related

- `external-libraries-workflow.md` - Core workflow
- `external-libraries-scenarios.md` - Common scenarios
- `.opencode/agent/subagents/core/general.md` - general agent
