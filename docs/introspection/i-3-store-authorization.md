# Use explicit store authorization

Linked Introspection issue: I-3

## Problem

Store namespace ownership is enforced with an assertion that optimized Python can remove.

## Recommended change

Replace the assertion with explicit namespace validation and an authorization exception, handle missing or malformed namespaces safely, and keep Studio-user bypass behavior unchanged.

## Verification

Cover matching user namespace, mismatched namespace, empty namespace, missing namespace, and Studio-user behavior; run the relevant auth tests under normal and optimized Python when practical.
