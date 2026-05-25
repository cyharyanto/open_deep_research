# Gate final reports on collected evidence

## Summary

**Context:** The final writer turns the research brief and collected findings into the user-facing answer with citations and a sources section.

**Problem:** The report is returned directly after one writer call. The benchmark harness has groundedness checks, but the request-time graph does not verify that cited claims are supported by collected notes before accepting the answer.

**Impact:** Unsupported or misattributed claims can reach users even when the graph has enough collected evidence to detect weak support or missing source references.

**Recommendation:** Add a lightweight runtime acceptance control for high-risk report sections, starting with deterministic source-presence checks and a bounded claim-support gate where deterministic checks are insufficient.

## Evidence

- Final report generation prompts for citations and returns the model output directly.
- The tests include a groundedness evaluator over `raw_notes`, showing the project already recognizes claim support as a quality dimension.
- No equivalent request-time citation/source-presence or support control runs before returning the report.

Related Introspection issue: /issues/4

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Add deterministic source-presence and citation-format checks before returning. | Low cost, catches missing or malformed source references. | Does not catch all unsupported claims. |
| B | Add a bounded claim-support pass for selected high-risk sections or sampled claims. | Directly targets unsupported claims while keeping scope controlled. | Adds latency and needs clear repair behavior. |
| C | Use the existing offline groundedness evaluator in production. | Reuses known rubric. | Likely too heavy as-is and risks turning this into an eval-platform change. |

## Recommended Plan

1. Start with deterministic checks that every cited URL/title in the report appears in collected findings or raw notes and that every source entry is referenced.
2. Add a bounded support check for high-risk sections, sampled claims, or reports above a length/source threshold.
3. On failure, repair the report with concrete feedback or return a clear unsupported-source warning rather than a confident answer.
4. Keep the control small and request-time focused; do not require a broad evaluation-system buildout.

## Acceptance Criteria

- [ ] A report with citations to sources absent from collected notes cannot be returned as-is.
- [ ] Weakly supported high-risk claims are repaired, removed, or clearly warned before the user sees the report.
- [ ] The added gate has bounded latency/cost controls.
- [ ] The linked issue is updated with this PR.
