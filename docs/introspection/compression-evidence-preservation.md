# Compression evidence preservation

## Summary

**Context:** Researcher branches gather tool evidence, compress it, and pass the compressed result to the supervisor as the branch output.

**Problem:** When compression fails after retries, the branch returns a generic compressed result while raw notes are not used by final report generation.

**Impact:** A branch can complete search work successfully but lose its evidence at the compression boundary.

**Recommendation:** Keep raw branch evidence available to final synthesis when compression fails, or mark that branch unusable with an explicit caveat.

## Evidence

- Source: [compression fallback](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L511-L585)
- Source: [final report input assembly](https://github.com/cyharyanto/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L607-L699)
- Linked issue: I-3

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Include raw notes in final synthesis whenever compression fails. | Preserves evidence and avoids false emptiness. | Can increase token pressure. |
| B | Add a smaller fallback compressor over raw tool outputs with stricter truncation and explicit source preservation. | Keeps final input bounded. | More implementation work. |
| C | Treat failed compression as a branch failure and stop or caveat the final answer. | Simple reliability semantics. | May discard useful raw evidence. |

## Recommended Plan

1. Add a branch output shape that carries `compressed_research`, `raw_notes`, and `compression_status` separately.
2. On compression failure, either run a bounded raw-evidence fallback or pass raw notes with a clear failure marker.
3. Update final report input assembly to include only verified evidence and explicit missing/failed branch caveats.
4. Add a test where compression fails after successful tool outputs and verify evidence is not replaced by a generic placeholder.

## Acceptance Criteria

- [ ] Compression failure does not erase successful raw research.
- [ ] Final synthesis can distinguish compressed evidence from compression failure state.
- [ ] Token-pressure behavior is bounded and documented in the code path.
- [ ] Issue I-3 is linked to this PR.
