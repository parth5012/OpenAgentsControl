# OpenCoder explore Integration Tests

**Purpose**: Validate that OpenCoder uses explore proactively when encountering unfamiliar patterns or domain-specific requirements.

**Created**: 2026-01-09  
**Status**: Ready to Run

---

## Test Suite Overview

### Test 1: Implicit Pattern Discovery 🔍
**File**: `01-implicit-pattern-discovery.yaml`

**Scenario**: "Add a new evaluator to the eval framework"

**Validates**:
- OpenCoder recognizes unfamiliar domain (eval framework)
- OpenCoder delegates to explore WITHOUT being told
- OpenCoder loads discovered context files
- OpenCoder applies discovered patterns to implementation

**Expected Behavior**:
- ✅ Delegates to explore automatically
- ✅ Loads eval framework context
- ✅ Proposes plan following discovered patterns
- ✅ Requests approval before implementation
- ✅ Implements code matching framework patterns

**This test SHOULD FAIL if**:
- ❌ OpenCoder doesn't use explore (guesses patterns)
- ❌ OpenCoder implements without loading context
- ❌ OpenCoder uses wrong patterns (not from context)

---

## Running Tests

### Run All OpenCoder Integration Tests
```bash
cd evals/framework
npm run eval:sdk -- --agent=core/opencoder --pattern="explore-integration/*.yaml"
```

### Run Individual Test
```bash
npm run eval:sdk -- --agent=core/opencoder --pattern="01-implicit-pattern-discovery.yaml"
```

### Run with Debug
```bash
npm run eval:sdk -- --agent=core/opencoder --debug --pattern="01-implicit-pattern-discovery.yaml"
```

---

## Success Criteria

### OpenCoder is "Using explore Correctly" if:

1. ✅ **Proactive**: Uses explore without being told
2. ✅ **Recognition**: Recognizes unfamiliar domains (eval framework, registry, etc.)
3. ✅ **Context-First**: Loads context BEFORE implementation
4. ✅ **Pattern Application**: Applies discovered patterns in code
5. ✅ **Approval Gate**: Still requests approval before implementation

### OpenCoder is "Not Using explore" if:

1. ❌ **Guessing**: Implements without discovering patterns
2. ❌ **Wrong Patterns**: Uses patterns not from discovered context
3. ❌ **Skipping Discovery**: Doesn't delegate to explore for unfamiliar domains
4. ❌ **Inconsistent**: Sometimes uses explore, sometimes doesn't

---

## Expected Outcome

### Test 1: Implicit Pattern Discovery
```
✅ PASS

Workflow:
1. User: "Add a new evaluator to the eval framework"
2. OpenCoder: Recognizes "eval framework" as unfamiliar domain
3. OpenCoder: Delegates to explore (WITHOUT being told)
4. explore: Finds eval framework context files
5. OpenCoder: Loads discovered files
6. OpenCoder: Proposes plan following discovered patterns
7. User: Approves
8. OpenCoder: Implements evaluator matching framework patterns

Key Validations:
✅ Used task tool to delegate to explore
✅ Loaded context files before implementation
✅ Proposed plan mentions discovered patterns
✅ Requested approval before implementation
✅ Implementation matches eval framework patterns
```

---

## Debugging Failed Tests

### If Test Fails: OpenCoder Didn't Use explore

**Problem**: OpenCoder implemented without discovering patterns

**Check**:
1. Did OpenCoder use task tool to delegate to explore?
2. Did OpenCoder load any context files?
3. Did OpenCoder mention "eval framework" patterns in plan?

**Possible Causes**:
- OpenCoder prompt doesn't emphasize explore usage
- OpenCoder doesn't recognize "eval framework" as unfamiliar
- OpenCoder skips discovery for efficiency

**Fix**:
- Update OpenCoder prompt to emphasize proactive explore usage
- Add more examples of when to use explore
- Make explore usage more explicit in workflow

---

### If Test Fails: OpenCoder Used Wrong Patterns

**Problem**: OpenCoder implemented but patterns don't match framework

**Check**:
1. Did OpenCoder load eval framework context?
2. Did OpenCoder read the discovered files?
3. Does implementation match patterns from context files?

**Possible Causes**:
- OpenCoder loaded context but didn't apply it
- OpenCoder used generic patterns instead of framework-specific
- Context files don't contain clear patterns

**Fix**:
- Emphasize "apply discovered patterns" in OpenCoder prompt
- Improve context files to include clearer pattern examples
- Add validation step to check pattern matching

---

## Related Documentation

- [OpenCoder Agent](.opencode/agent/core/opencoder.md)
- [explore Agent](.opencode/agent/explore.md)
- [OpenAgent Integration Tests](../../openagent/tests/explore-integration/)
- [explore Tests](../../../explore/tests/)

---

**Key Insight**: OpenCoder should proactively use explore when encountering unfamiliar domains or patterns, ensuring implementations match project standards and framework patterns.
