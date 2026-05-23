# Delegated research failure handling

## Summary

A failed delegated research branch should not be treated as completed research. The supervisor should either return an explicit failed-branch result to the supervisor loop or stop with a recoverable error before final report generation.

## Evidence

- Issue: I-2
- Source: [delegated research execution](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L288-L342)

## Recommended change

1. Replace the broad delegated-research exception path with branch-level handling, for example by gathering with per-task results or `return_exceptions=True`.
2. Convert each failed branch into a `ToolMessage` that names the failed research topic and includes actionable error context for the supervisor.
3. Remove the unconditional true branch in the token-limit check so non-token exceptions are not collapsed into the same path.
4. Stop or retry the research phase when all required delegated branches fail.

## Verification

- Add a focused test or harness stub where one delegated researcher raises and another succeeds.
- Confirm the supervisor receives a failed-branch tool result instead of ending with only previous notes.
- Confirm a token-limit exception still follows the intended recovery path.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Failed delegated research is represented explicitly in supervisor state.
- [ ] The graph does not proceed as successful research when required branches failed silently.
