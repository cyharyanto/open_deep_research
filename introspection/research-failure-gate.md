# Research failure completion gate

## Summary

**Context:** Deep Researcher delegates research topics to parallel researcher subgraphs and then synthesizes the collected notes into the final report.

**Problem:** A delegated researcher, tool, or model failure can end the supervisor path without marking the research phase incomplete. Final report generation can then proceed from missing, partial, or error-only notes.

**Impact:** Users can receive a confident report that omits required evidence instead of seeing that research did not complete reliably.

**Recommendation:** Preserve successful sibling results, carry explicit per-worker failures, and gate final synthesis when required evidence is insufficient.

## Evidence

- Supervisor delegation awaits worker results together and currently treats any exception as a terminal research phase.
- Final report generation writes from whatever findings are present and does not distinguish sufficient evidence from an empty or failed research set.
- The linked Introspection issue is I-1.

## What I Found

The current control flow has two separate responsibilities collapsed into one terminal path: ending the research loop and declaring that enough evidence exists for synthesis. When worker dispatch fails, the graph can take the same downstream path used for intentional completion.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Use per-worker result envelopes and gather with exception capture, then pass both successful notes and failures to the supervisor | Keeps successful sibling work and makes failures explicit | Requires a small result schema and supervisor prompt/update changes |
| B | Fail the whole research phase on any delegated worker exception | Simple and safe against false-success reports | Discards successful sibling work and may reduce robustness for partial outages |
| C | Keep current control flow but inject a generic caveat into the final report on dispatch errors | Minimal code churn | Still weak for deciding whether enough evidence exists |

## Recommended Plan

1. Represent each delegated research result as either successful evidence or a structured failure with the topic, failed tool/model phase, and actionable error summary.
2. Collect delegated results without letting one exception skip all sibling results.
3. Add an evidence-sufficiency check before final report generation that stops or produces a clear incomplete-research response when no successful evidence exists, or caveats synthesis when evidence is partial.
4. Keep successful raw notes available for downstream groundedness checks.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] A failed delegated worker cannot be silently converted into normal research completion.
- [ ] Successful sibling research is preserved when another worker fails.
- [ ] Final synthesis either receives sufficient evidence or clearly reports/caveats incomplete research.
