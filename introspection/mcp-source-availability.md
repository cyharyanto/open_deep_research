# Configured MCP source availability

## Summary

**Context:** Deep Researcher can combine built-in search with configured MCP tools so users can direct research toward private or specialized source surfaces.

**Problem:** When an MCP server or configured tool list cannot be loaded, the loader returns an empty MCP list. If any fallback tool remains, the researcher continues without surfacing that the configured MCP source was unavailable.

**Impact:** A user can receive a report from fallback tools while the intended configured source surface was silently omitted.

**Recommendation:** Distinguish no MCP configuration from configured-but-unavailable MCP, and make configured-source outages actionable to the graph before synthesis.

## Evidence

- MCP client setup exceptions are swallowed and converted to an empty tool list.
- The researcher only fails when the total available tool list is empty, so configured MCP failure is hidden whenever Tavily, native search, or another non-MCP tool remains.
- The linked Introspection issue is I-2.

## What I Found

The current tool assembly path treats “no MCP tools are available” as a single state even though it can mean either “none were configured” or “configured sources failed to load.” Those states need different downstream behavior.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Return a typed configured-source availability result from MCP loading and let the researcher/final synthesis gate on failures | Clear distinction between absent config and outage; supports caveated partial reports | Requires small API change between tool assembly and graph nodes |
| B | Raise immediately when configured MCP cannot be loaded | Simple and prevents silent omission | May be too strict when MCP is optional alongside public search |
| C | Add an MCP failure tool message while continuing with fallback tools | Preserves fallback work and informs the model | Still needs a policy for whether configured MCP was required |

## Recommended Plan

1. Treat configured MCP with a URL/tool list as an expected source surface, separate from absent MCP config.
2. When configured MCP cannot connect, authenticate, or load requested tools, return an actionable failure object or tool message instead of `[]` alone.
3. Add policy/config semantics for optional versus required configured MCP sources if both modes are needed.
4. Ensure final synthesis stops or caveats the report when a required configured source failed.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Configured MCP load failure is not indistinguishable from no MCP configuration.
- [ ] Runs with fallback tools surface configured MCP outages before or during synthesis.
- [ ] The final report path can stop or caveat when an intended source surface was unavailable.
