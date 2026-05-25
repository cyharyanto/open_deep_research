# Preserve partial research results

## Summary

parallel research failure handling so one failed worker does not erase successful sibling work.

## Evidence

Related Introspection issue: I-3.

## What I Found

The current parallel gather path exits the supervisor phase on any delegated researcher exception and forwards only prior notes. The fix should wrap each delegated task, keep successful outputs, and return explicit failed-topic messages for retry or disclosure.

## Recommended Plan

1. Add the smallest code-level contract that prevents the failure mode.
2. Add focused unit or graph-level coverage for the failing path.
3. Keep the user-facing report honest when the system has partial coverage or missing evidence.

## Acceptance Criteria

- [ ] Issue I-3 is linked to this PR.
- [ ] The recommended control is implemented or explicitly superseded by a better reviewed option.
- [ ] The failing path has a regression check.
