# Surface configured MCP source availability

## Summary

**Context:** The researcher can use Tavily/native web search plus a configured allowlist of MCP tools, including authenticated tools for source-specific or private data.

**Problem:** MCP load, auth, or client failures currently collapse to an empty MCP tool list. If web search remains available, the run can continue without telling the supervisor or user that the configured source-specific tools were unavailable.

**Impact:** Users can receive a web-only report when they expected configured internal or authenticated sources to be included.

**Recommendation:** Treat configured MCP source availability as an explicit contract: optional MCP can be skipped, but required or source-specific MCP unavailability should be surfaced before the system answers as if research was complete.

## Evidence

- `load_mcp_tools` returns an empty list for invalid MCP configuration, missing auth tokens, or MCP client load exceptions.
- `get_all_tools` can still return search and core tools, so the researcher only fails when no tools at all are available.
- The researcher prompt can still include MCP-specific context from configuration even when MCP tools were not loaded.

Related Introspection issue: /issues/2

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Add a required/optional MCP mode and fail fast or ask for user action when required MCP is unavailable. | Clear semantics and safest for private-source research. | Requires a small config/UI decision. |
| B | Always return a supervisor-visible unavailable-source message when MCP was configured but no tools loaded. | Minimal config change and improves transparency. | May be noisy for intentionally optional MCP setups. |
| C | Continue silently but remove MCP prompt context when tools are unavailable. | Reduces model confusion. | Does not tell users configured sources were skipped. |

## Recommended Plan

1. Decide and encode whether configured MCP is required, optional, or source-specific for the current run.
2. When configured MCP tools cannot load, return explicit availability state to the graph instead of only `[]`.
3. If MCP is required/source-specific, stop before final report generation or include a clear partial-source warning.
4. Ensure prompt MCP context is only injected when tools are actually available or the unavailability message is part of the context.

## Acceptance Criteria

- [ ] A configured required/source-specific MCP outage cannot be hidden by remaining web search tools.
- [ ] Optional MCP behavior is explicit and does not create false source-coverage expectations.
- [ ] The supervisor or user receives actionable text for auth/interaction-required and load-failure cases.
- [ ] The linked issue is updated with this PR.
