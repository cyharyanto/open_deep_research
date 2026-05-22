# Final source consistency

## Summary

**Context:** Deep Researcher writes a final sourced report from compressed research findings and asks the writer model to include citations.

**Problem:** The runtime path returns the writer model output directly. It does not check whether final citations are present in the gathered findings before returning the report.

**Impact:** Users can receive a polished report with unsupported references, which weakens trust in a system whose core value is sourced research.

**Recommendation:** Add a bounded source-consistency gate or repair path that matches final citations against gathered source material before the report is returned.

## Evidence

- Final report generation builds a prompt from the research brief, messages, and findings, invokes the writer model, then returns `final_report.content`: [source](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L620-L659).
- Groundedness checking exists in the offline evaluator harness, not as a runtime acceptance gate: [source](https://github.com/cyharyanto/open_deep_research/blob/main/tests/evaluators.py#L156-L187).

## What I Found

The prompt strongly asks for sources, and the evaluation harness can measure groundedness after the fact. The production graph still lacks a bounded acceptance step that catches final citations that were not present in the collected research notes.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Extract URLs from gathered findings and final report, then fail or repair when final URLs are not in the gathered set. | Deterministic, bounded, and easy to test. | Only checks citation provenance, not every claim. |
| B | Ask a repair model to rewrite unsupported citation spans using only gathered sources. | Better user experience when the issue is fixable. | Adds cost and another model step. |
| C | Add broad claim verification before return. | Highest theoretical coverage. | Too expensive and easy to overbuild for a first reliability gate. |

## Recommended Plan

1. Start with deterministic URL/source extraction from compressed findings and the final report.
2. Reject or repair reports that cite sources absent from gathered findings.
3. Add a clear incomplete-source error when no gathered sources are available but the report includes citations.
4. Keep broader claim correctness outside this first gate unless source matching proves insufficient.
5. Add focused tests for supported citations, unsupported citations, and no-source final reports.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Final citations are checked against gathered source material before return.
- [ ] Unsupported citations trigger repair or a clear failure state.
- [ ] The first implementation stays bounded to source consistency rather than broad correctness judging.
