# Large-report fallback can cut source evidence mid-boundary

## Summary

**Context:** Deep Researcher joins compressed research notes and asks a final writer model to synthesize the report.

**Problem:** When the final writer hits a token limit, the fallback slices the aggregate findings string by character count and retries.

**Impact:** Large tasks can lose a partial note, source list, or citation boundary while still producing a final report that appears fully sourced.

**Recommendation:** Budget findings by source-aware units and make any unavoidable omission explicit before retrying final generation.

## Evidence

- [Final report token fallback](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L621-L682) calculates a character limit, slices the joined findings string, and retries generation.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Preserve whole researcher notes and source sections, dropping lower-priority notes only at boundaries. | Maintains citation integrity. | Needs note prioritization. |
| B | Summarize oversized notes into bounded, source-preserving chunks before final writing. | Keeps broader coverage. | Adds model cost and potential compression loss. |
| C | Stop and return a partial-report warning when all findings cannot fit safely. | Avoids false completeness. | Less convenient for users on very large tasks. |

## Recommended Plan

1. Represent findings as structured note units with source lists instead of one joined string at fallback time.
2. Apply token budgeting at whole-note or whole-source boundaries.
3. Preserve a list of omitted notes/sources and pass that list to the final writer when partial generation is allowed.
4. Return a clear partial-report warning if safe truncation cannot preserve enough evidence.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Token-limit fallback never slices through a source list or citation-bearing note.
- [ ] Omitted findings are tracked and either surfaced to the final writer/user or block final generation.
- [ ] The report cannot imply complete source coverage when fallback dropped evidence.
