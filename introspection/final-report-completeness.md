# Final report fallback can omit research without a completeness signal

## Summary

**Context:** Deep Researcher combines compressed findings from multiple research units into a final sourced report.

**Problem:** When final report generation hits a token limit, the recovery path slices the findings string from the start and retries without preserving which sections or sources were omitted.

**Impact:** Large research runs can produce a polished report that looks complete even though later research units and sources were dropped from the writer's input.

**Recommendation:** Preserve coverage metadata during token recovery or explicitly mark the report as partial with the omitted topics/sources.

## Evidence

- The final writer builds a prompt from the research brief, original messages, and joined findings in [deep_researcher.py](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L641-L647).
- On token-limit errors, it estimates a character budget, slices `findings` from the prefix, and retries in [deep_researcher.py](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L661-L683).
- A successful retry returns a normal final report without a coverage marker, source-range record, or partial-answer notice.

## What I Found

The current fallback is useful because it attempts recovery instead of failing immediately. The missing control is provenance preservation: once the findings string is truncated, neither the writer nor the user can tell which research units were excluded.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Chunk findings by research unit/source and select chunks with an explicit included/omitted manifest. | Keeps source coverage inspectable and supports a clear partial-report notice. | More implementation work than string slicing. |
| B | If truncation is needed, fail with a user-visible error instead of producing a report. | Avoids false completeness. | Less helpful for broad tasks where a partial report is acceptable. |
| C | Summarize or recompress oversized findings before final writing, preserving source lists per chunk. | Maintains a fuller answer under context pressure. | Adds another model step and needs source-preservation checks. |

## Recommended Plan

1. Represent final-report inputs as research-unit chunks with topic, source list, and content length.
2. On token pressure, choose chunks deliberately and record both included and omitted units.
3. Pass a compact coverage manifest into the final writer so it cannot present omitted areas as covered.
4. Surface a partial-report note to the user whenever findings are omitted.
5. Verify with an oversized findings fixture that omitted chunks are named and the generated report does not cite or imply coverage from dropped content.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Token-limit recovery preserves which research units and sources were included or omitted.
- [ ] The writer receives explicit partial-coverage context when findings are dropped.
- [ ] Users are not shown a complete-looking report when material findings were omitted.
