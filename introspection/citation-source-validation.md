# Validate citations against sources

## Summary

citation acceptance so final reports cannot cite sources that no longer map to gathered evidence.

## Evidence

Related Introspection issue: I-5.

## What I Found

The current source contract is prompt-only across compression and final synthesis. The fix should carry a lightweight source inventory through the handoff and validate final citations against gathered URLs before accepting the report.

## Recommended Plan

1. Add the smallest code-level contract that prevents the failure mode.
2. Add focused unit or graph-level coverage for the failing path.
3. Keep the user-facing report honest when the system has partial coverage or missing evidence.

## Acceptance Criteria

- [ ] Issue I-5 is linked to this PR.
- [ ] The recommended control is implemented or explicitly superseded by a better reviewed option.
- [ ] The failing path has a regression check.
