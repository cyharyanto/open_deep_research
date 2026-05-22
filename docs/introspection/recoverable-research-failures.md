# Recoverable research failures

## Summary

**Context:** The supervisor delegates research topics to researcher subgraphs and then uses their compressed notes to write the final report.

**Problem:** A delegated researcher exception currently ends the research phase without returning an explicit failed-worker result or partial-failure state.

**Impact:** A user can receive a normal-looking report that silently omits part or all of the requested research.

**Recommendation:** Treat delegated researcher failures as first-class research results: either return an explicit failed-worker tool message that the supervisor can recover from, or stop final report generation with a partial-report warning.

## Evidence

- Introspection issue: I-2.
- Source: [`src/open_deep_research/deep_researcher.py`](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L288-L340).

## What I Found

The supervisor runs all delegated researchers through `asyncio.gather`. Any exception from that batch reaches a broad exception handler. Because the condition includes `or True`, every exception takes the same branch and returns `END` with only prior notes and the research brief. The final writer can then continue without knowing a worker failed.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Use `asyncio.gather(..., return_exceptions=True)` and convert each failed worker into a `ToolMessage` that names the topic and error class. | Preserves partial results and lets the supervisor decide whether to retry, narrow scope, or disclose partial coverage. | Requires prompt/update work so the supervisor handles failed-worker messages consistently. |
| B | Fail closed when any delegated worker raises, returning an explicit partial-failure state before final report generation. | Simple and prevents false completeness. | Less useful when most research units succeeded. |
| C | Retry failed workers once with reduced context or reduced tool set, then emit a failed-worker message if retry fails. | Better recovery for transient failures. | More complexity and cost; still needs a disclosure path after retry exhaustion. |

## Recommended Plan

1. Start with Option A: make each delegated worker produce either compressed research or an explicit failed-worker tool result tied to the original research topic.
2. Update the supervisor prompt or control flow so failed-worker messages require a recovery decision before `ResearchComplete`.
3. Add a final-report guard that refuses to present a complete answer when all research units failed, and clearly labels partial coverage when only some failed.
4. Verify with a stubbed researcher that raises for one delegated topic and succeeds for another.

## Acceptance Criteria

- [ ] Issue I-2 is linked to this PR.
- [ ] A delegated researcher exception cannot be converted into a normal complete report without an explicit partial-failure marker.
- [ ] Partial success preserves successful notes and names failed topics.
- [ ] Total research failure produces a user-visible failure or partial-report warning instead of a polished report.
