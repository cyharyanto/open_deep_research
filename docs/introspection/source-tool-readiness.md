# Source-tool readiness

## Summary

**Context:** The researcher loop needs at least one source-gathering tool to perform deep research.

**Problem:** Tool assembly always includes reflection and completion controls, so the current no-tools guard can pass even when search is disabled or configured MCP source tools are unavailable.

**Impact:** A run can complete without retrieving evidence, producing an unsupported report instead of a clear setup error.

**Recommendation:** Track source-capable tools separately from control tools and fail fast when none are available.

## Evidence

- [Tool assembly](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L449-L597)
- [Researcher no-tools guard](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L383-L389)

## What I Found

The tool list starts with ResearchComplete and think_tool before adding search or MCP tools. SearchAPI.NONE returns no source tool, and MCP loading can return an empty list for missing configuration, missing required stored tokens, or connection/tool-loading failure. The researcher only checks len(tools), so control tools make the guard pass.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Return source tools and control tools separately from tool assembly. | Clear contract and direct guard. | Requires small call-site changes. |
| B | Annotate tools with metadata such as source_capable and count those before running. | Less disruptive to callers. | Metadata conventions can drift unless tested. |

## Recommended Plan

1. Add an explicit source-tool readiness check after search/MCP assembly.
2. Return a descriptive configuration error when no source-capable tool is available.
3. Preserve MCP setup errors instead of collapsing them into an empty tool list.
4. Add a focused regression check for search_api=none and unavailable configured MCP tools.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Reflection/completion tools no longer satisfy source-tool readiness.
- [ ] Missing search/MCP source tools produce an actionable failure before research starts.
- [ ] MCP connection or configuration failures are distinguishable from an intentional no-MCP setup.
