# Surface delegated research failures

Linked Introspection issue: I-5

## Problem

A failed delegated researcher can end the research phase without preserving branch-level failure context.

## Recommended change

Replace the broad all-or-nothing gather path with per-branch result collection, preserve successful compressed notes, convert failures into explicit tool messages, and decide whether to retry or report partial coverage before final synthesis.

## Verification

Cover one successful branch plus one failing branch, all branches failing, and token-limit-specific handling so failures are visible and successful work is not discarded.
