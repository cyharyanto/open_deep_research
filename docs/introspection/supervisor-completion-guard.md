# Supervisor completion guard

## Summary

**Context:** The supervisor coordinates delegated research and decides when enough evidence exists for final synthesis.

**Problem:** The current supervisor can finalize before delegated research has valid results: mixed completion/delegation calls are accepted as done before queued research runs, and delegated researcher exceptions are caught as a normal end state.

**Impact:** A user can receive a completed report that is based on stale, partial, or missing research.

**Recommendation:** Treat completion as valid only after queued research work has been resolved and valid notes are available; fail closed or surface partial-failure state when delegated research fails.

## Evidence

- [Supervisor termination and delegation path](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L246-L342)

## What I Found

The supervisor checks for completion before processing all tool calls. If a model response includes both ResearchComplete and ConductResearch, the graph exits without executing the queued research. Separately, the delegated research execution catches all exceptions because the exception branch is always true, then returns END with only existing notes.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Process ConductResearch calls before honoring ResearchComplete, then require at least one valid delegated result before END. | Smallest change and matches the existing graph shape. | Still needs a clear partial-failure payload for failed sub-researchers. |
| B | Split supervisor completion into a separate validation node that checks queued work, notes, and failures. | Makes the completion contract explicit and easier to test. | More graph changes. |

## Recommended Plan

1. Execute or explicitly reject queued ConductResearch calls before accepting ResearchComplete.
2. Remove the catch-all success branch and distinguish token-limit recovery from unrecoverable delegated-research failures.
3. Return descriptive tool messages for per-researcher failures and fail closed if no valid research notes remain.
4. Add a focused regression check for mixed completion/delegation and delegated-research exception paths.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Supervisor completion cannot skip queued research work.
- [ ] Delegated-research failures are visible to downstream nodes instead of treated as successful completion.
- [ ] A run with no valid delegated notes cannot proceed as a normal completed research phase.
