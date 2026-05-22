# Source tool availability gate

## Summary

**Context:** Focused researchers need at least one evidence-gathering tool, such as search or a configured MCP tool, to perform deep research.

**Problem:** The toolset always includes control/reflection tools, so the current non-empty check cannot tell whether any source-gathering tool is available.

**Impact:** With search disabled, failed MCP loading, or missing MCP auth, the graph can continue into a source-free research loop.

**Recommendation:** Separate evidence tools from control tools and fail configuration before the researcher starts if no evidence-gathering capability is available.

## Evidence

- Source: [tool assembly](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L569-L597)
- Source: [researcher availability check](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L379-L389)
- Linked issue: I-4

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Return evidence tools and control tools separately from tool assembly. | Clear and extensible. | Touches call sites. |
| B | Add metadata/classification to tools and check for at least one evidence tool. | Smaller change if metadata is already reliable. | Native provider tools need consistent classification. |
| C | Fail only for explicit `search_api=none` and no MCP tools configured. | Minimal. | Misses runtime MCP/auth loading failures. |

## Recommended Plan

1. Classify tools as evidence-gathering versus control/reflection/completion.
2. Make researcher startup fail with a clear configuration error if no evidence tool is usable.
3. Surface MCP loading/auth failure distinctly from an intentional no-MCP configuration.
4. Add tests for search disabled, MCP unavailable, and at least one valid evidence tool.

## Acceptance Criteria

- [ ] Researcher startup requires at least one usable evidence-gathering tool.
- [ ] Search-disabled and MCP-failed configurations fail clearly instead of producing source-free research.
- [ ] Control tools remain available but do not satisfy the evidence-tool gate.
- [ ] Issue I-4 is linked to this PR.
