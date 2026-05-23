# MCP token scope

## Summary

Authenticated MCP credentials should be scoped to the server or resource they were minted for. Reusing a single user-level token cache across configured MCP servers can send stale credentials to the wrong endpoint.

## Evidence

- Issue: I-5
- Source: [MCP token storage and fetch](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L302-L383)

## Recommended change

1. Include the configured MCP server/resource in the token cache key or stored token metadata.
2. Before returning cached credentials, verify they match the current `mcp_config.url` resource.
3. Delete or ignore cached tokens when the configured server changes.
4. Preserve the existing expiration cleanup behavior for matching cached tokens.

## Verification

- Add a store-backed unit test or stub where a valid token exists for server A and the run config switches to server B.
- Confirm the old token is not returned for server B and a new token exchange is attempted.
- Confirm unchanged server config still reuses a valid unexpired token.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Cached MCP credentials are bound to the configured server/resource.
- [ ] Server changes cannot reuse stale bearer tokens.
