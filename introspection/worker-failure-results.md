# Parallel worker result collection

## Summary

**Context:** The supervisor can delegate multiple research topics to researcher subgraphs in parallel.

**Problem:** A single researcher exception can propagate out of the batch and send the supervisor to the end state without a structured record of each worker's success or failure.

**Impact:** Final synthesis can run with incomplete research context and no clear indication that one delegated topic failed.

**Recommendation:** Collect per-worker success/error records before deciding whether synthesis is allowed.

## Evidence

- Parallel researcher calls are awaited as one batch.
- The surrounding exception handler ends the supervisor phase for any exception.
- The end-state update uses previously recorded supervisor notes rather than an explicit result for the failed worker and completed siblings.

Linked Introspection issue: I-3.

## Recommended Plan

1. Collect worker outputs with explicit per-worker status instead of treating the batch as all-or-nothing.
2. Preserve successful compressed research and raw notes even when another worker fails.
3. Return actionable ToolMessages for failed workers, including the research topic and bounded error reason.
4. Decide whether to continue, retry failed topics, or block final synthesis based on required worker coverage.
5. Add tests for one-success/one-failure and all-failure batches.

## Acceptance Criteria

- [ ] A single worker failure does not discard successful sibling outputs.
- [ ] Failed worker topics are visible to the supervisor/final decision path.
- [ ] Final synthesis is blocked or clearly labeled when required research failed.
- [ ] Issue I-3 is linked to this PR.
