# MCP source availability

## Summary

**Context:** Deep Researcher can use configured MCP tools alongside public search tools so users can ground research in source systems that are specific to their task.

**Problem:** MCP configuration, auth, or server-load failures are converted into an empty tool list. If public search remains available, the researcher can continue without the configured MCP tools.

**Impact:** A report that should use private or required configured sources can be produced from public search only, without telling the user that the intended evidence source was unavailable.

**Recommendation:** Make MCP source availability an explicit contract: required configured tools should fail closed or ask for reauthorization, while optional tools should be reported as unavailable to the researcher.

## Evidence

- MCP loading returns an empty list when auth/config prerequisites are missing or invalid: [source](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L464-L479).
- MCP connection failures are caught and also returned as an empty list: [source](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L498-L504).
- Complete tool assembly extends the active tool list with whatever MCP tools loaded, with no unavailable-tool state returned to the graph: [source](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L570-L597).

## What I Found

The tool-loading path is tolerant of missing MCP tools, which is useful when MCP is optional. The same behavior is risky when the configured MCP server is the user's required source of truth. The graph currently has no way to distinguish “no MCP needed” from “MCP was configured but unavailable.”

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Add a required/optional flag for MCP tools and fail closed when required tools cannot load. | Clear user-facing behavior and strongest source contract. | Requires product decision on default semantics. |
| B | Always continue, but inject an unavailable-tool message into researcher context. | Smallest behavior change. | Still allows unsupported final reports unless prompts reliably react. |
| C | Disable public fallback whenever MCP config is present. | Simple to reason about. | Too strict for mixed public/private research tasks. |

## Recommended Plan

1. Add or derive explicit required-vs-optional MCP semantics.
2. Return a structured tool-loading result that includes loaded tools and unavailable configured tools.
3. At graph entry or researcher setup, fail closed or ask for reauthorization when required tools are unavailable.
4. For optional tools, add a clear researcher-visible note so the final answer can avoid claiming those sources were used.
5. Add a focused test for configured MCP auth failure while Tavily remains enabled.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Configured required MCP tools cannot silently disappear from a report run.
- [ ] Optional MCP unavailability is visible to the researcher or user.
- [ ] Public search fallback is intentional and represented in state or prompt context.
