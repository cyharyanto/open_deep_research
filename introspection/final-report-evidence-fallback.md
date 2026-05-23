# Final report retry can silently drop researched findings

## Summary

**Context:** The final report writer combines the research brief, user messages, and gathered findings into the user-facing deep research report.

**Problem:** On token-limit errors, the retry path truncates the findings string by prefix character count. If the retry succeeds, the final report is returned without saying that some findings or sources were omitted.

**Impact:** Long research runs can lose later subtopics or source lists while presenting a complete-looking report with incomplete coverage.

**Recommendation:** Replace silent prefix truncation with evidence-aware compaction or an explicit partial-report disclosure that preserves source coverage and omitted-scope details.

## Evidence

- Source code: https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L634-L683
- Related Introspection issue: I-5

## What I Found

The fallback optimizes for producing a final answer, but it treats the findings blob as an ordered string. That can preserve early evidence while dropping later delegated research units and source lists, and the report prompt still asks for comprehensive coverage.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Compact findings by source/subtopic before retrying, preserving a manifest of included and omitted sections. | Best user trust and coverage. | More implementation work than simple truncation. |
| B | Return a partial-report state when truncation is required, including omitted scope. | Honest and simple. | User may need to rerun with narrower scope. |
| C | Keep truncation but append a disclosure of omitted character range. | Smallest change. | Character ranges are not meaningful to users and may still lose source coverage. |

## Recommended Plan

1. Represent findings as per-research-unit records during final report preparation rather than one opaque string.
2. On token-limit retry, compact or select records with an included/omitted manifest instead of slicing by prefix.
3. Ensure any omitted research scope is surfaced in the final response or in a recoverable state.
4. Add a focused test that creates oversized findings with late sources and verifies the retry path does not silently drop them.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Token-limit fallback preserves source/subtopic accounting.
- [ ] Users can tell when a report is partial or when evidence was omitted.
- [ ] Tests cover a long-findings retry where later findings would have been lost by prefix truncation.
