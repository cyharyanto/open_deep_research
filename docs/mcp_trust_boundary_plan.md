# MCP Trusted-Server Boundary Plan

## Problem

Authenticated MCP setup exchanges a configured subject token with the configured MCP base URL before the client verifies that the server is trusted.

## Recommended path

1. Add an application-owned allowlist for authenticated MCP base URLs.
2. Normalize configured URLs before comparison, including scheme, host, port, and path base.
3. Refuse token exchange when `auth_required` is enabled and the normalized URL is not trusted.
4. Return a user-visible setup error that names the connector host and required action without including token material.
5. Keep unauthenticated MCP behavior unchanged.

## Alternatives

- Per-run consent prompt: useful for interactive setup, but weaker for unattended LangGraph runs unless consent is persisted and auditable.
- Trust all user-supplied URLs: simplest, but it preserves the current accidental disclosure path.
- Disable authenticated MCP entirely: safest short-term fallback, but removes a core integration mode.

## Open questions

- Should trust be configured by deployment environment, assistant configuration, organization policy, or a combination?
- Should redirects during token exchange be disallowed or constrained to the same trusted origin?
- What error shape should LangGraph Studio show when a connector is blocked?
