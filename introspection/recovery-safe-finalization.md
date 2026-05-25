# Recovery-safe final report finalization

## Summary

**Context:** The final writer receives compressed research findings and writes the user-facing report, with retry logic for context-limit errors.

**Problem:** Token-limit retries cut the concatenated findings by raw character prefix, and finalization clears the compressed notes even on report-generation error paths.

**Impact:** Later source-backed sections can be omitted from long reports, and recovery after a failed finalization depends on lower-level raw notes rather than the compressed evidence prepared for the report.

**Recommendation:** Preserve recoverable compressed notes on failed finalization and compact or batch findings by topic/source boundaries instead of raw prefix truncation.

## Evidence

- Final report generation joins compressed `notes` into one findings string.
- On token-limit errors it slices that string by character count and retries.
- Every return path applies an override that clears compressed notes, including non-token errors and retry exhaustion.

Related Introspection issue: /issues/3

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Compact findings into source-aware chunks before retry and preserve `notes` until final report succeeds. | Keeps source coverage and improves recovery. | Requires chunking/merge design. |
| B | Batch final report sections by research topic, then synthesize an executive summary. | Scales better for long research. | More orchestration and more model calls. |
| C | Fail with a recoverable state when token limits persist. | Simple and avoids unsupported truncation. | Less helpful than a partial but source-aware report. |

## Recommended Plan

1. Preserve compressed notes whenever final report generation fails or requires user/action recovery.
2. Replace raw prefix truncation with source-aware compaction: keep topic headings, source lists, and explicit omission notes.
3. Reserve prompt/output budget before retrying rather than using the full model context estimate for findings.
4. Add a long-findings fixture that proves later sources are not silently cut off.

## Acceptance Criteria

- [ ] Failed finalization leaves the compressed findings needed to retry or recover.
- [ ] Token-limit recovery does not cut through source entries or silently drop the tail without an omission marker.
- [ ] Long-report retries preserve topic/source coverage proportionate to the configured budget.
- [ ] The linked issue is updated with this PR.
