# Bind MCP token cache to server

## Summary

the MCP token cache reusing a bearer token after the configured server changes.

## Evidence

Related Introspection issue: I-2.

## What I Found

The current token key is per user rather than per MCP server/resource. The fix should key cached tokens by normalized MCP origin/resource, verify the cached token belongs to the current server before use, and clear stale data when the MCP config changes.

## Recommended Plan

1. Add the smallest code-level contract that prevents the failure mode.
2. Add focused unit or graph-level coverage for the failing path.
3. Keep the user-facing report honest when the system has partial coverage or missing evidence.

## Acceptance Criteria

- [ ] Issue I-2 is linked to this PR.
- [ ] The recommended control is implemented or explicitly superseded by a better reviewed option.
- [ ] The failing path has a regression check.
