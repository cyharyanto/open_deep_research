# Use raw notes after compression failure

## Summary

compression failure fallback so successfully gathered evidence is still available to final synthesis.

## Evidence

Related Introspection issue: I-4.

## What I Found

The current compression failure path returns raw notes but only the compressed error string becomes the supervisor finding. The fix should pass bounded raw notes or a safe extract forward with an explicit incomplete-compression marker.

## Recommended Plan

1. Add the smallest code-level contract that prevents the failure mode.
2. Add focused unit or graph-level coverage for the failing path.
3. Keep the user-facing report honest when the system has partial coverage or missing evidence.

## Acceptance Criteria

- [ ] Issue I-4 is linked to this PR.
- [ ] The recommended control is implemented or explicitly superseded by a better reviewed option.
- [ ] The failing path has a regression check.
