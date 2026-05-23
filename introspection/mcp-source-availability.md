# Configured MCP source failures can disappear during research

## Summary

**Context:** Deep Researcher can be configured with MCP tools so research workers can use private or specialized sources alongside web search.

**Problem:** MCP loading returns an empty list on missing auth, invalid config, or connection failure. The researcher still has reflection and completion tools, so it does not detect that no external source tool is available.

**Impact:** A user can configure MCP as the intended source and receive a report that never queried it, without a visible explanation that the configured source was unavailable.

**Recommendation:** Treat source-tool availability separately from helper tools and surface configured MCP failures before final report generation.

## Evidence

- MCP loading: https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L449-L524
- Researcher tool setup: https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L365-L425
- Related Introspection issue: I-4

## What I Found

The assembled tool list always includes ResearchComplete and think_tool. That makes a simple non-empty tool-list check insufficient: when search is disabled and MCP fails, the researcher can still run but has no actual evidence-gathering tool.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Return structured source-tool availability from tool assembly, including MCP failure reasons. | Gives the graph deterministic routing and user-facing error context. | Requires a small contract change around tool assembly. |
| B | Raise immediately when configured MCP tools cannot load and no other source tool exists. | Simple and prevents false research. | Less graceful for transient MCP outages. |
| C | Add an explicit MCP-unavailable tool message to the researcher and let it decide. | Keeps the model in the loop. | Riskier because the model may still proceed without enough evidence. |

## Recommended Plan

1. Separate helper tools from evidence-gathering tools in the assembly contract.
2. Track configured MCP failures with a concise reason: missing auth, invalid config, connection failure, or no configured tools found.
3. Before researcher execution, fail clearly or route to a user-visible partial-source state when no evidence-gathering tool is available.
4. Add tests for search disabled plus MCP unavailable, and for web search available plus MCP unavailable.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Configured MCP failures are not silently converted into normal research.
- [ ] A researcher cannot proceed with only reflection/completion tools as its source surface.
- [ ] Tests cover missing-auth, connection-failure, and no-source-tool scenarios.
