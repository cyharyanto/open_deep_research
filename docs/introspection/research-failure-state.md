# Research failure state

## Summary

**Context:** Deep Researcher delegates independent research tasks, compresses each result, then writes a final report from the collected notes.

**Problem:** A delegated research exception can end the research phase with only prior notes, and compression exhaustion is returned as ordinary compressed research text.

**Impact:** Users can receive a polished final answer even though one or more required research branches failed or produced only an error sentinel.

**Recommendation:** Treat failed or incomplete research as explicit graph state and keep it out of the normal findings path unless the final report is clearly marked incomplete.

## Evidence

- Supervisor delegation runs sub-research with `asyncio.gather`, then catches any exception and returns the research phase as ended because the condition includes `or True`: [source](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L288-L342).
- Compression exhaustion returns `Error synthesizing research report: Maximum retries exceeded` as the normal `compressed_research` value: [source](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L565-L585).

## What I Found

The graph has a good high-level shape, but it lacks a distinct incomplete-research state. Once a delegated branch fails, the supervisor can stop research and pass whatever notes exist to the final writer. Once compression fails, the failure text can be treated as if it were a normal research finding.

## Recommended Plan

1. Replace all-or-nothing delegated research handling with per-task results, using explicit success and failure records.
2. Add state fields or a small result object for incomplete research, failed topics, and failed compression.
3. Decide at the supervisor boundary whether failures are recoverable, require retry, or should stop final report generation.
4. If partial reporting is allowed, make the final report prompt receive an explicit incomplete-state summary and require visible caveats.
5. Add a focused unit or graph-level test for a failed sub-research task and a failed compression attempt.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Delegated research exceptions cannot be silently converted into a complete research phase.
- [ ] Compression exhaustion cannot enter `notes` as ordinary source material.
- [ ] The graph either retries, stops with a clear error, or returns an explicitly partial report.
