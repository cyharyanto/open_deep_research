# Configured MCP tools can disappear without a user-visible downgrade

## Summary

**Context:** Deep Researcher can combine public search tools with user-configured MCP tools, including authenticated private or specialized sources.

**Problem:** MCP auth, configuration, or connection failures can resolve to an empty tool list, after which research continues with the remaining tools.

**Impact:** A report can omit configured private or specialized sources while looking like the requested tool-backed research completed normally.

**Recommendation:** Distinguish intentionally absent MCP tools from configured-but-unavailable MCP tools, and require recovery or a visible downgrade before continuing.

## Evidence

- [Token and MCP loading paths](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L352-L504) return no tools for missing auth inputs, token exchange failure, invalid config, or connection exceptions.
- [Tool assembly](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L569-L596) appends the MCP result to the rest of the tool list, so public search can continue.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Fail fast when MCP is configured but unavailable. | Prevents hidden source omissions. | Users lose public-search fallback unless they reconfigure. |
| B | Continue only after adding an explicit unavailable-tool message to the model and final response. | Preserves partial utility. | Needs careful wording so the model does not bury the warning. |
| C | Retry token exchange or server loading before downgrading. | Handles transient MCP failures. | More latency and retry policy decisions. |

## Recommended Plan

1. Return a structured tool-availability result instead of only a list of loaded tools.
2. Mark configured-but-unavailable MCP tools separately from tools that were not configured.
3. Choose a default policy: fail fast for authenticated/private tools, or continue only with a required visible downgrade.
4. Add acceptance coverage for token failure, server connection failure, and configured tool name mismatch.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Configured MCP tool unavailability is not silently treated as no MCP configuration.
- [ ] The supervisor/researcher or final report receives a clear downgrade signal when continuing without configured MCP tools.
- [ ] Private-source research cannot be answered from public search alone without a user-visible caveat.
