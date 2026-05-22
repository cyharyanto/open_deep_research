# Delegated research failure handling

## Summary

**Context:** The supervisor delegates independent research branches and then passes branch outputs into the final report path.

**Problem:** Any delegated-branch exception currently ends the research phase using only previously collected notes, so the final report can look complete even when a requested branch failed.

**Impact:** A rate limit, credential issue, tool failure, or model error in one branch can silently remove that branch from the answer.

**Recommendation:** Preserve branch-level status and make final synthesis choose explicitly between retrying, stopping, or continuing with a visible caveat.

## Evidence

- Source: [supervisor delegation and exception path](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L288-L342)
- Linked issue: I-2

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Remove the unconditional catch-all and let branch exceptions fail the run. | Simple and prevents silent partial answers. | One bad branch can block reports that could be useful with caveats. |
| B | Capture per-branch failure objects, retry retryable failures, and pass unrecovered failures to final synthesis with explicit caveat rules. | Best user experience for partial research. | Requires state and prompt changes. |
| C | Return a supervisor-level error when any branch fails after retry. | Clear failure semantics. | Less graceful for broad research where partial results are acceptable. |

## Recommended Plan

1. Replace the unconditional exception path with typed branch outcomes: success, retryable failure, and terminal failure.
2. Add a bounded retry policy for transient delegated-branch failures.
3. Decide final-report behavior for terminal failures: stop, or continue only with explicit missing-branch caveats.
4. Add a focused test using a failing researcher branch to verify the report path cannot silently drop the branch.

## Acceptance Criteria

- [ ] The unconditional delegated-research catch-all is removed.
- [ ] Failed research branches are visible in state and final-report inputs.
- [ ] The final answer cannot look complete when a requested branch failed unrecovered.
- [ ] Issue I-2 is linked to this PR.
