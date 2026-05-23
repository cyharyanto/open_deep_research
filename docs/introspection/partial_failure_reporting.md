# Research failures can still produce final reports

## Summary

**Context:** Deep Researcher delegates research topics to subgraphs, compresses each result, and then synthesizes a final report.

**Problem:** Delegated research exceptions can end the research phase with prior notes, and compression failures are passed forward as research content without structured partial-failure state.

**Impact:** Users can receive a complete-looking final report even when one or more required research branches failed or produced only error content.

**Recommendation:** Make research-unit completion explicit and gate final report generation on either successful completion or a clearly marked partial result.

## Evidence

- [Delegated research exception handling](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L288-L342) ends the phase on any caught exception because the exception branch is unconditional.
- [Compression fallback](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L540-L584) returns error text as the compressed research value after retries.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Add structured per-research-unit status and block final generation when required units fail. | Strongest correctness guarantee; simplest user contract. | Requires deciding whether any partial answer is acceptable. |
| B | Allow partial reports but require explicit failed-unit summaries in final writer context and user-facing output. | Preserves useful partial work. | More prompt and UI/product judgment. |
| C | Retry failed units with narrowed context before marking partial failure. | Reduces transient failures. | More cost and latency. |

## Recommended Plan

1. Add a typed result shape for each delegated research unit: success, failed, skipped, or partial.
2. Remove the catch-all success fallback and preserve exception details in bounded, user-safe form.
3. Treat compression retry exhaustion as partial failure, not ordinary research content.
4. Decide whether final generation should block or produce an explicitly labeled partial report when required units fail.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Delegated research exceptions cannot look like normal completed research.
- [ ] Compression retry exhaustion is carried as structured partial-failure state.
- [ ] Final report generation either blocks or clearly labels incomplete research.
