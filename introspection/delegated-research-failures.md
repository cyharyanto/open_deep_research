# Delegated research failures can be hidden before synthesis

## Summary

**Context:** Deep Researcher delegates focused research topics to worker subgraphs, then synthesizes the returned findings into a final report.

**Problem:** A delegated worker failure can end the research phase without preserving a failure result for that topic or requiring an explicit partial-report path.

**Impact:** Users can receive a normal-looking final report even when one requested research path failed before producing findings.

**Recommendation:** Capture delegated worker exceptions per research unit, return explicit failure or partial-result tool messages, and gate final synthesis on either all required units succeeding or a deliberate partial-report decision.

## Evidence

- The supervisor launches delegated worker tasks and awaits them together in [deep_researcher.py](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L288-L342).
- The surrounding handler catches any exception and returns to the end of the research phase with only prior notes, so the final writer can continue without knowing which delegated topic failed.
- Python's asyncio gather propagates the first task exception by default, so a single failed delegated task can enter this broad handler.

## What I Found

The root issue is not parallel execution itself. The risk comes from collapsing all delegated-task failures into an unannotated research stop. That loses the association between a failed topic and the final synthesis input.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Use per-task exception capture and emit a failure ToolMessage for each failed topic. | Preserves topic-level failure context and lets the supervisor decide whether to retry, narrow scope, or report partial results. | Requires careful message wording so the model does not treat a failure as evidence. |
| B | Fail the graph immediately when any delegated research unit raises. | Safest for avoiding false completeness. | Less graceful when most research succeeded and a partial answer would be acceptable. |
| C | Retry failed delegated units before surfacing failure. | Can recover transient search/model/tool outages. | Needs bounded retry policy and still needs explicit failure state after retries. |

## Recommended Plan

1. Wrap each delegated worker invocation so exceptions are captured with the original research topic and tool call id.
2. Replace the broad silent end path with either explicit failed-unit ToolMessages or a graph error that stops synthesis.
3. Add a small helper that classifies successful, failed, and skipped research units before raw notes are aggregated.
4. Make final synthesis proceed only when failures are resolved, or when the report prompt receives an explicit partial-report instruction listing missing topics.
5. Verify with a stubbed worker failure that the final report is not produced as if all delegated research succeeded.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Failed delegated research units remain visible by topic and tool call id.
- [ ] The final report cannot silently omit failed research units.
- [ ] Verification covers at least one delegated worker exception path.
