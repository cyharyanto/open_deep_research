# Recover delegated research failures

## Summary

**Context:** Deep Researcher delegates independent research topics to researcher subgraphs and then writes a single final report from the collected notes.

**Problem:** If delegated research execution raises an exception, the supervisor can end the research phase and final writing can continue from whatever notes existed before the failed batch.

**Impact:** A user can receive a polished report that silently omits a failed subtopic.

**Recommendation:** Preserve successful partial results, record failed research topics explicitly, and make final writing conditional on either retrying, continuing with a visible partial-report status, or asking the supervisor to adapt.

## Evidence

- [Supervisor delegation error path](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L288-L342) awaits delegated subgraphs together and exits on the broad exception branch.
- Linked Introspection issue: /issues/1

## What I Found

The delegated research batch is treated as one unit. When an exception escapes the delegated subgraph calls, the current implementation does not attach a tool message for the failed topic or keep successful sibling results from the same batch before proceeding to report generation.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Use per-task result handling with explicit failure objects and successful partial results | Small, local, preserves current graph shape | Requires prompt/update logic so the supervisor responds to partial failures |
| B | Fail the whole graph with a user-visible error when any delegated task fails | Simple and safe | Loses successful partial research and may be harsh for long reports |
| C | Retry failed delegated topics automatically with bounded attempts | Can recover transient failures | Needs careful caps and can increase cost/latency |

## Recommended Plan

1. Change delegated research execution to collect successes and exceptions per topic instead of aborting the whole batch.
2. Emit clear tool messages for failed topics and preserve raw/compressed notes for successful topics.
3. Route back to the supervisor when failures are recoverable, or mark the final report as partial when the run must continue.
4. Add a focused test with one successful delegated task and one failing delegated task.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] One delegated research failure no longer erases successful sibling results.
- [ ] Final report generation cannot present missing research as complete without an explicit partial/failure state.
- [ ] Verification covers mixed success/failure delegation.
