# Final synthesis evidence gate

## Summary

**Context:** Deep Researcher writes the final answer from the research brief, conversation history, and accumulated worker notes.

**Problem:** Final writing currently accepts whatever notes are present, including empty findings or error-only compressed research.

**Impact:** Users can receive a polished deep research report when the system did not gather usable evidence.

**Recommendation:** Add a minimum evidence gate before final report generation.

## Evidence

- Final report generation joins the notes list and passes the result directly into the final prompt.
- There is no check for empty findings, worker error strings, source-bearing notes, or minimum coverage before the model writes the final report.
- Compression can return a generic maximum-retries error string as compressed research.

Linked Introspection issue: I-4.

## Recommended Plan

1. Define the minimum evidence contract for final synthesis, such as at least one non-error research note with source-bearing content.
2. Treat known worker failure strings and empty notes as insufficient evidence.
3. Return a clear recovery response when evidence is insufficient, including whether the user should retry, adjust configuration, or reconnect a source provider.
4. Keep final report generation unchanged for evidence-sufficient runs.
5. Add tests for empty notes, error-only notes, and valid source-bearing notes.

## Acceptance Criteria

- [ ] Empty findings do not reach the final writer as a normal research report request.
- [ ] Error-only worker output triggers a recovery response, not a polished report.
- [ ] Valid research notes still produce the normal final report path.
- [ ] Issue I-4 is linked to this PR.
