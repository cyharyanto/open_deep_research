# Delegated research failures can be hidden as completed research

## Summary

**Context:** The supervisor delegates research topics to researcher subgraphs and later passes gathered notes to the final report writer.

**Problem:** Delegated researcher execution is wrapped in a broad exception handler. Because the condition includes an unconditional true branch, any exception ends the research phase using only prior notes.

**Impact:** A final report can omit a requested subtopic after a worker failure while giving the user no clear failure or partial-result signal.

**Recommendation:** Preserve per-subtask failure state, return a tool message for failed delegated work, and let the supervisor decide whether to retry, adjust scope, or proceed with an explicit gap.

## Evidence

- Source code: https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L288-L342
- Related Introspection issue: I-3

## What I Found

The current handler catches exceptions around the full parallel delegation batch and exits the subgraph. It does not attach the failed topic, exception category, or a recovery instruction to supervisor messages, so the final writer receives no reliable signal that research coverage is incomplete.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Use per-task results with return_exceptions-style handling and convert failures into ConductResearch tool messages. | Keeps the supervisor in control and avoids losing successful worker results. | Requires careful formatting so the model treats failures as gaps, not evidence. |
| B | Fail the whole graph on any delegated worker exception. | Prevents false completion. | Worse user experience for partial transient failures. |
| C | Retry failed delegated tasks before reporting failure to the supervisor. | Helps transient provider/tool failures. | Needs limits to avoid runaway cost or latency. |

## Recommended Plan

1. Preserve successful worker outputs even when sibling workers fail.
2. Convert each failed delegated task into a clear tool result naming the failed research topic and recoverable error category.
3. Let the supervisor loop decide whether to retry or call completion with an explicit gap.
4. Add a focused test with one successful and one failing delegated worker.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] A single worker failure no longer erases the whole batch outcome.
- [ ] Final state preserves unrecovered failed-task context.
- [ ] Tests cover partial failure and full failure paths.
