# Source-grounded final synthesis

## Summary

**Context:** Deep Researcher collects compressed research notes and asks the final writer to produce a comprehensive cited report.

**Problem:** The final writer accepts any generated response, and the token-limit retry path truncates gathered findings from the front without preserving source coverage or disclosing omitted material.

**Impact:** Long or citation-heavy research can drop later findings and still produce a report that appears complete.

**Recommendation:** Add source-aware pruning and a final source-coverage gate before accepting a report.

## Evidence

- Introspection issue: I-4.
- Source: [`src/open_deep_research/deep_researcher.py`](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L620-L683).
- Source: [`src/open_deep_research/prompts.py`](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/prompts.py#L228-L307).

## What I Found

The prompt asks for citations and a source list, but there is no code-level acceptance check for citation coverage. When the final writer hits a token limit, the retry path reduces the `findings` string with prefix slicing. That can remove later research units or sources without telling the final writer which sources were omitted or requiring a partial-report disclosure.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Track sources per compressed research unit, prune whole units or source groups, and disclose omitted units in the final prompt. | Preserves provenance boundaries and avoids arbitrary mid-source truncation. | Requires modest state shape changes. |
| B | Add a post-generation citation/source checker that compares final report links or source identifiers against gathered notes. | Directly prevents accepted reports with missing source coverage. | Needs source extraction logic and a repair path. |
| C | Combine source-aware pruning with a post-generation coverage check. | Best protection for long reports. | More implementation work. |

## Recommended Plan

1. Start with source-aware pruning: store each compressed research unit with its topic, sources, and content length so fallback can remove or summarize complete units instead of slicing the raw joined string.
2. Add a retry prompt section that states which research units were omitted and requires the final answer to label coverage as partial.
3. Add a lightweight post-generation check that verifies a Sources section exists and that cited/source URLs overlap the retained findings.
4. Decide the product threshold for failing closed versus returning a clearly labeled partial report.

## Acceptance Criteria

- [ ] Issue I-4 is linked to this PR.
- [ ] Token-limit fallback does not silently prefix-truncate a joined findings string.
- [ ] Accepted reports include source coverage for retained findings.
- [ ] Omitted or partial research is disclosed instead of presented as comprehensive.
