# Typed synthesis inputs

## Summary

**Context:** The final report writer receives supervisor notes as the research findings for synthesis.

**Problem:** The note extraction path collects every supervisor tool message, including planning reflections, overflow errors, and generic failure placeholders, and passes them to the final writer as findings.

**Impact:** The final writer lacks a reliable distinction between sourced evidence, internal planning, and operational failure state.

**Recommendation:** Type supervisor outputs before final synthesis so evidence, reflections, and failures are carried separately with explicit use rules.

## Evidence

- Source: [note extraction](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L599-L601)
- Source: [final prompt input](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L641-L647)
- Linked issue: I-5

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Store separate lists for evidence notes, reflections, and failures in graph state. | Clearest downstream contract. | Requires state migration in graph code. |
| B | Filter supervisor tool messages by tool name when building final findings. | Smaller implementation. | Still weak for future tool types unless classification is maintained. |
| C | Keep all messages but wrap them in typed XML/JSON sections for the final writer. | Prompt-friendly and lower code churn. | Still relies partly on prompt discipline. |

## Recommended Plan

1. Introduce typed supervisor output fields for evidence, reflection, and failure/limit messages.
2. Update note extraction to include only evidence in the final report findings section.
3. Pass failures separately with instructions for caveats or stopping behavior.
4. Add tests that `think_tool` reflections and overflow messages are not included as research findings.

## Acceptance Criteria

- [ ] Final report findings contain research evidence only.
- [ ] Reflections and operational failures remain available but are not mislabeled as evidence.
- [ ] The final writer gets explicit rules for how to handle failed or skipped branches.
- [ ] Issue I-5 is linked to this PR.
