# Declared MCP source availability

## Summary

**Context:** Deep Researcher can combine web search with configured MCP tools so users can ground research in private or domain-specific sources.

**Problem:** When MCP configuration, authentication, or server loading fails, the MCP tools are omitted and the run can continue with remaining tools.

**Impact:** A report can look complete even though the configured source set was not available.

**Recommendation:** Make MCP availability part of the researcher-visible contract before research starts, and define when fallback search is acceptable.

## Evidence

- Introspection issue: I-3.
- Source: [`src/open_deep_research/utils.py`](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L449-L597).

## What I Found

The MCP loader returns an empty list when the config is incomplete, when auth tokens are unavailable, or when the MCP client cannot load tools. The combined tool list can still include completion, reflection, and web search tools, so the researcher is not forced to notice that configured MCP tools are missing.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Return a researcher-visible status message when configured MCP tools are unavailable. | Preserves fallback search while making source loss explicit. | Requires clear prompt guidance so the researcher discloses missing configured sources. |
| B | Fail closed when MCP tools are configured but unavailable. | Strongest protection for private-source workflows. | Can block useful web-only research when MCP is optional. |
| C | Add an explicit config flag such as `allow_mcp_fallback` to choose fail-closed or disclose-and-continue behavior. | Fits both strict and exploratory workflows. | Adds configuration surface and UI copy. |

## Recommended Plan

1. Add a small MCP availability object or tool message that records expected tool names, loaded tool names, and unavailable reason classes.
2. Default to fail closed when MCP is configured and no fallback flag is set; if fallback is allowed, inject a visible warning into researcher context.
3. Preserve existing name-conflict and allowlist behavior, but distinguish an empty selected tool list from a failed MCP load.
4. Verify with stubbed config cases: missing auth token, connection failure, selected tool absent, and successful load.

## Acceptance Criteria

- [ ] Issue I-3 is linked to this PR.
- [ ] Configured MCP unavailability is visible to the researcher and, when relevant, the user.
- [ ] Strict workflows can prevent fallback web-only reports.
- [ ] Optional workflows can continue only with an explicit fallback marker.
