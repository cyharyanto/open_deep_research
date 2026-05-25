# Evidence-only final synthesis

## Summary

**Context:** The final writer receives collected research notes and turns them into the user-facing report.

**Problem:** Supervisor control messages, including planning reflections and overflow errors, can be included in the same notes channel as successful research findings.

**Impact:** The final report can treat internal planning or control failures as source-backed research evidence.

**Recommendation:** Split successful research evidence from control/error messages and pass only evidence notes into final report generation.

## Evidence

- [Supervisor completion note extraction](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L255-L262) sends tool-call notes into final writing.
- [Supervisor reflection tool messages](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L268-L280) create non-evidence tool messages.
- [Overflow control errors](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L315-L321) are also tool messages.
- [Note extraction](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L599-L601) returns all tool messages without filtering.
- Linked Introspection issue: /issues/2

## What I Found

The system already has separate concepts for compressed research and raw notes, but the supervisor-level notes extraction is too broad. It does not distinguish successful ConductResearch outputs from reflection/control messages.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Filter supervisor notes to successful ConductResearch outputs only | Small and direct | Needs an explicit place to store errors for supervisor recovery |
| B | Introduce typed note records with kind: evidence, reflection, error | Most robust for future routing | Larger state/schema change |
| C | Keep current state but strip known prefixes before final writing | Fastest patch | Brittle and likely to miss new control messages |

## Recommended Plan

1. Add a narrow evidence extraction helper that selects only successful ConductResearch results for final findings.
2. Store reflection and failure messages separately so the supervisor can reason about them without sending them to the final writer as evidence.
3. Update final report generation to consume evidence notes only.
4. Add tests that prove think_tool reflections and overflow errors are absent from the final findings input.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Final report input contains only successful research evidence.
- [ ] Reflection and control-error messages remain available for recovery/debugging but are not labeled as findings.
- [ ] Verification covers reflection and overflow-error cases.
