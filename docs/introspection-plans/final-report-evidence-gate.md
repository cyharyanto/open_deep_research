# Final report evidence gate

## Summary

The final writer should require successful research evidence before producing a long-form answer. Empty or insufficient notes should produce a clear recovery response instead of an unsupported report.

## Evidence

- Issue: I-3
- Source: [supervisor termination](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L254-L262)
- Source: [final report generation](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L620-L652)

## Recommended change

1. Track successful research evidence separately from supervisor reflection and error messages.
2. Before invoking the final writer, require at least one successful research note and no unrecovered required-source failure.
3. Return a user-facing insufficient-evidence response when the gate fails, including whether the user can retry, narrow scope, or fix configuration.
4. Keep the gate distinct from delegated-branch exception handling so both premature completion and failed execution are covered.

## Verification

- Add a test or harness stub where the supervisor ends without any `ConductResearch` result.
- Confirm the final writer is not invoked when notes are empty.
- Confirm a normal successful research run still writes the report.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Empty research notes cannot produce a final research report.
- [ ] Users receive a clear recovery response when evidence is missing.
