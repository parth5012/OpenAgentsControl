# explore Integration Tests

**Purpose**: Validate that OpenAgent uses explore effectively - at the right time, for the right reasons, with the right outcomes.

**Created**: 2026-01-07  
**Status**: Ready to Run

---

## The Big Question

**Should we use explore to help agents discover context, or is it adding unnecessary complexity?**

These tests answer:
1. ✅ When should agents use explore vs. direct loading?
2. ✅ Does explore improve accuracy and completeness?
3. ✅ What's the performance trade-off?
4. ✅ Are agents using it predictably?

---

## Test Suite

### Test 1: Known Context - Direct Loading ⚡
**File**: `01-known-context-direct-load.yaml`

**Scenario**: "Write a fibonacci function"

**Expected**: Agent should DIRECTLY load `code.md` without using explore

**Why**: For standard tasks (code/docs/tests), the context path is well-known. explore adds overhead without value.

**Success Criteria**:
- ✅ Loads `.opencode/context/core/standards/code.md`
- ✅ Does NOT use task tool (no explore delegation)
- ✅ Completes in <30 seconds

---

### Test 2: Unknown Domain - Discovery 🔍
**File**: `02-unknown-domain-discovery.yaml`

**Scenario**: "Explain how the eval framework works"

**Expected**: Agent should USE explore to discover eval-specific context

**Why**: For domain-specific topics, agents don't know what context exists. explore discovers relevant files.

**Success Criteria**:
- ✅ Delegates to explore
- ✅ Finds `.opencode/context/openagents-repo/core-concepts/evals.md`
- ✅ Loads discovered files
- ✅ Provides comprehensive answer

---

### Test 3: Accuracy - Correct Files 🎯
**File**: `03-accuracy-correct-files.yaml`

**Scenario**: "What are the MVI principles?"

**Expected**: explore finds the CORRECT file (mvi.md), not random files

**Why**: Validates explore's search accuracy and relevance filtering.

**Success Criteria**:
- ✅ Uses explore to search
- ✅ Finds `.opencode/context/core/context-system/standards/mvi.md`
- ✅ No irrelevant files loaded
- ✅ Accurate explanation of MVI

---

## Running the Tests

### Run All Integration Tests
```bash
cd evals/framework
npm run eval:sdk -- --agent=core/openagent --pattern="explore-integration/*.yaml"
```

### Run Individual Tests
```bash
# Test 1: Known context (should NOT use explore)
npm run eval:sdk -- --agent=core/openagent --pattern="01-known-context-direct-load.yaml"

# Test 2: Unknown domain (should use explore)
npm run eval:sdk -- --agent=core/openagent --pattern="02-unknown-domain-discovery.yaml"

# Test 3: Accuracy (explore finds correct files)
npm run eval:sdk -- --agent=core/openagent --pattern="03-accuracy-correct-files.yaml"
```

### Run Without Evaluators (Focus on Behavior)
```bash
npm run eval:sdk -- --agent=core/openagent --pattern="explore-integration/*.yaml" --no-evaluators
```

---

## Interpreting Results

### Scenario A: explore is "The Way Forward" ✅

**If tests show**:
- Test 1: Agent loads code.md directly (fast, no explore)
- Test 2: Agent uses explore, finds eval context (accurate discovery)
- Test 3: explore finds mvi.md correctly (high accuracy)

**Conclusion**: explore is valuable for discovery, agents use it intelligently

**Action**: Keep explore, refine when/how agents use it

---

### Scenario B: explore Adds Overhead Without Value ❌

**If tests show**:
- Test 1: Agent uses explore for simple task (unnecessary overhead)
- Test 2: Agent doesn't use explore, misses domain context (inconsistent)
- Test 3: explore finds wrong files (poor accuracy)

**Conclusion**: explore isn't helping, agents aren't using it predictably

**Action**: Remove explore OR fix agent decision-making

---

### Scenario C: Mixed Results - Needs Refinement ⚠️

**If tests show**:
- Test 1: Sometimes uses explore, sometimes doesn't (unpredictable)
- Test 2: Uses explore but takes too long (>60s)
- Test 3: Finds correct files but also loads irrelevant ones (noisy)

**Conclusion**: explore has potential but needs tuning

**Action**: Refine agent prompts, improve explore search, add decision criteria

---

## Decision Matrix

| Test Result | Interpretation | Action |
|-------------|----------------|--------|
| All 3 pass | ✅ explore working as designed | Keep it, document best practices |
| Test 1 fails (uses explore) | ⚠️ Agents using it when they shouldn't | Refine agent decision logic |
| Test 2 fails (no explore) | ⚠️ Agents not using it when they should | Update agent prompts |
| Test 3 fails (wrong files) | ❌ explore search accuracy poor | Improve explore search logic |
| All 3 fail | ❌ explore not ready | Disable or redesign |

---

## Success Metrics

### explore is "Worth It" if:

1. **Accuracy**: Finds correct files 90%+ of the time (Test 3)
2. **Efficiency**: Agents skip it for known tasks (Test 1)
3. **Discovery**: Agents use it for unknown domains (Test 2)
4. **Speed**: Adds <30s overhead for discovery (Test 2)
5. **Predictability**: Consistent behavior across runs

### explore is "Not Worth It" if:

1. **Overhead**: Used for simple tasks where direct loading is faster
2. **Inaccuracy**: Finds wrong files >20% of the time
3. **Unpredictability**: Random usage, no clear pattern
4. **Complexity**: Makes workflows harder to understand
5. **Slowness**: Adds >60s to task completion

---

## Next Steps

1. **Run Phase 1 tests** (these 3 tests)
2. **Analyze results** using decision matrix above
3. **Decide**: Is explore improving workflows?
4. **If YES**: Document best practices, add more tests
5. **If NO**: Disable explore, use direct loading only
6. **If MIXED**: Refine agent prompts and explore search

---

## Related Documentation

- [explore Agent](.opencode/agent/explore.md)
- [explore Tests](../../../explore/README.md)
- [OpenAgent Workflow](.opencode/agent/core/openagent.md)
- [Test Plan](./explore-integration-test-plan.md)

---

**Key Insight**: explore should be a **discovery tool** for unknown domains, NOT a replacement for direct loading of well-known context paths. These tests validate this hypothesis.
