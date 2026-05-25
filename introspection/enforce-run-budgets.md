# Enforce run budgets

## Summary

**Context:** Deep Researcher exposes configuration for concurrency, iterations, content length, and search behavior, then uses those values to launch parallel model and search work.

**Problem:** Several limits are advertised in UI metadata and prompts but are not enforced by schema validation or runtime caps before fan-out.

**Impact:** Direct API usage or a misconfigured assistant can create runs that exceed intended cost, latency, and rate-limit envelopes.

**Recommendation:** Add schema-level and runtime validation for the fan-out controls that materially affect parallel model/search work.

## Evidence

- [Concurrency and iteration config](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/configuration.py#L64-L118) uses UI metadata for min/max values.
- [Content-length config](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/configuration.py#L141-L151) also uses UI metadata for bounds.
- [Tavily search fan-out](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/utils.py#L44-L110) summarizes every unique result from the provided query list concurrently.
- Official Pydantic field docs describe numeric validation constraints through Field arguments such as ge/le rather than custom UI metadata.
- Linked Introspection issue: /issues/3

## What I Found

The graph honors configured values at runtime but does not guarantee that those values stay inside the advertised ranges. The search tool also has no query-list length contract before concurrent search and summarization work begins.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Add Pydantic ge/le constraints and validate Tavily query list length | Clear and local | Needs compatibility check with OAP configuration UI |
| B | Clamp values at runtime in addition to schema validation | Robust against older saved assistants | Silent clamping needs user-visible explanation |
| C | Reject out-of-range runs with explicit configuration errors | Safer and transparent | Existing out-of-range saved configs may fail until updated |

## Recommended Plan

1. Add schema constraints for concurrency, supervisor iterations, researcher tool-call iterations, max content length, and output-token settings where ranges are known.
2. Add a search-query count cap before Tavily fan-out and return a descriptive tool error when exceeded.
3. Decide whether out-of-range saved assistant configs should be rejected or clamped with a warning.
4. Add tests for valid boundary values and rejected oversized values.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] API/config inputs cannot exceed advertised fan-out limits without a clear error or documented clamp.
- [ ] Search query lists are capped before concurrent external calls begin.
- [ ] Verification covers schema and runtime boundaries.
