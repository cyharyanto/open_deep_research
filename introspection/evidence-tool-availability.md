# Research tool availability gate

## Summary

**Context:** Deep Researcher can be configured with search providers and MCP tools that supply the evidence for a research report.

**Problem:** The researcher currently treats the presence of reflection/completion control tools as sufficient tool availability, even when configured source-gathering tools are unavailable.

**Impact:** A run can proceed without the intended source access and still produce a report-shaped answer.

**Recommendation:** Add a live evidence-tool gate before the researcher loop starts.

## Evidence

- Source tool assembly always includes ResearchComplete and think_tool before adding search or MCP tools.
- MCP connection, auth, or configuration failures return an empty MCP tool list.
- The researcher only checks whether the total tool list is empty.

Linked Introspection issue: I-2.

## Recommended Plan

1. Split tool assembly metadata into control tools and evidence-gathering tools.
2. When a user/configuration requests MCP or a source provider, require at least one matching live evidence tool before invoking the researcher model.
3. Return an actionable error for unavailable MCP auth/configuration instead of letting the model continue with only control tools.
4. Add a small unit test for MCP-unavailable/source-disabled cases that asserts the run fails or clearly degrades before synthesis.

## Acceptance Criteria

- [ ] The researcher cannot start a normal evidence-backed research loop with only reflection/completion tools.
- [ ] Configured MCP/source-provider failures produce an actionable message.
- [ ] Existing valid Tavily/native-search flows still bind their evidence tools.
- [ ] Issue I-2 is linked to this PR.
