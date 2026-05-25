# Recoverable delegated research failures

## Summary

**Context:** The supervisor delegates research topics to worker subgraphs and then writes a final answer from the returned compressed findings.

**Problem:** A worker subgraph exception currently ends the research phase with only prior notes, so a failed delegation can look like completed research.

**Impact:** Users can receive a polished report that omits a failed branch of research instead of seeing a retry, a partial-results warning, or a request to recover.

**Recommendation:** Make delegated research failures explicit supervisor tool results and require the supervisor or finalization step to acknowledge unresolved failures before writing the final report.

## Evidence

- `src/open_deep_research/deep_researcher.py` runs delegated researcher subgraphs together and catches exceptions around the full batch.
- The exception path returns the research phase as ended with notes extracted from prior supervisor messages.
- Python's default gather behavior propagates the first raised exception to the awaiter, so one failed worker can route the whole batch into this catch path.

Related Introspection issue: /issues/1

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Use per-worker result handling and return a `ToolMessage` for each failed delegation. | Preserves successful workers, gives the supervisor actionable failure context, and avoids silent completion. | Requires designing concise failure content for the supervisor. |
| B | Fail the whole graph before final report generation when any worker raises. | Simple and safe for correctness. | Less useful when partial results could still help the user. |
| C | Retry failed workers automatically before reporting failure. | Helps transient failures. | Can add cost and still needs explicit failure surfacing after retry exhaustion. |

## Recommended Plan

1. Replace batch-level success/failure handling with per-worker outcomes, or use an explicit `return_exceptions` pattern and convert failures into supervisor-visible tool messages.
2. Remove the catch-all success-style ending for non-token failures.
3. Add a finalization guard that refuses a confident final report when unresolved worker failures remain.
4. Cover at least no-tools configuration and one worker exception path with focused tests or a stubbed graph check.

## Acceptance Criteria

- [ ] A failed delegated worker cannot be silently dropped from the research notes.
- [ ] The final report either incorporates a clear partial-results warning or asks for recovery when delegated research failed.
- [ ] Successful sibling worker results remain available when one worker fails, if the chosen design supports partial results.
- [ ] The linked issue is updated with this PR.
