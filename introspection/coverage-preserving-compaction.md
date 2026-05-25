# Preserve coverage during compaction

## Summary

final-report token-limit recovery so long reports compact by topic and source rather than cutting off the tail.

## Evidence

Related Introspection issue: I-6.

## What I Found

The current retry path truncates the findings string from the end. The fix should compact findings by research topic/source, preserve coverage markers, and disclose or retry omitted slices.

## Recommended Plan

1. Add the smallest code-level contract that prevents the failure mode.
2. Add focused unit or graph-level coverage for the failing path.
3. Keep the user-facing report honest when the system has partial coverage or missing evidence.

## Acceptance Criteria

- [ ] Issue I-6 is linked to this PR.
- [ ] The recommended control is implemented or explicitly superseded by a better reviewed option.
- [ ] The failing path has a regression check.
