# Final evidence gate

## Summary

**Context:** Final synthesis should only write an authoritative report when the research phase produced usable evidence.

**Problem:** The final writer runs with empty, partial, or error-only findings and clears notes on the normal return path.

**Impact:** Upstream research failures can become a polished unsupported answer instead of a recoverable failure or retry path.

**Recommendation:** Add an evidence contract before final synthesis and return a recoverable failure when the contract is not met.

## Evidence

- [Final report generation](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L620-L690)
- [Final report prompt](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/prompts.py#L228-L253)

## What I Found

Final report generation joins notes into findings and invokes the model without checking whether the findings are present, source-bearing, or only error text. The return path clears notes even when upstream state is insufficient for a source-grounded report.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Add a pre-writer guard that requires non-empty source-bearing notes and no unrecoverable error markers. | Small, direct, and fail-closed. | Needs a robust definition of source-bearing notes. |
| B | Carry a structured research status from the supervisor into final synthesis. | More reliable than parsing note text. | Requires broader state changes across supervisor/researcher outputs. |

## Recommended Plan

1. Define a minimal evidence contract for final synthesis, ideally via structured research status rather than free-text parsing.
2. Refuse normal report generation when findings are empty, only errors, or marked partial without enough sources.
3. Preserve failure details and return a user-facing retry/reconfiguration message.
4. Add a focused regression check for empty notes and error-only notes.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Empty or error-only findings do not produce a normal final report.
- [ ] Failure details survive long enough for the user or operator to recover.
- [ ] Valid source-bearing findings still produce the normal report.
