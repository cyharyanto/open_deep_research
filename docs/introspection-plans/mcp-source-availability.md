# MCP source availability handling

## Summary

Configured MCP sources should not disappear silently when they fail to load. If a run is configured to use MCP tools, unavailable required sources should be surfaced before the researcher falls back to public search.

## Evidence

- Issue: I-4
- Source: [MCP loading](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L462-L504)
- Source: [tool assembly](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L554-L577)

## Recommended change

1. Represent MCP load failures as explicit unavailable-source results instead of returning the same empty list used for optional absence.
2. Distinguish optional MCP configuration from required configured sources.
3. When configured required MCP tools are unavailable, stop with a clear configuration/auth/source error or return an explicit tool result the researcher must account for.
4. Keep public search fallback available only when MCP was not required for the task or configuration.

## Verification

- Add a harness stub where MCP config names a tool but the MCP client fails to connect.
- Confirm the researcher does not proceed with only Tavily/native search as if the configured source loaded.
- Confirm no-MCP configurations still use search normally.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Required configured MCP sources cannot fail closed into ordinary public search.
- [ ] Users can tell whether source configuration or auth needs attention.
