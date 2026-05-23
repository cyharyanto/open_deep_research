# Store namespace authorization relies on a debug-only assert

## Summary

**Context:** Deep Researcher uses LangGraph store namespaces scoped by authenticated user identity for per-user state such as MCP tokens.

**Problem:** The store authorization hook uses a Python assert for the namespace check. Python can omit assert statements when optimization is enabled, so this is not a dependable authorization boundary.

**Impact:** If the service is launched with optimized Python settings, cross-user store namespace access may not be denied by this hook.

**Recommendation:** Replace the assertion with an explicit authorization failure and add a focused test that verifies a non-Studio user cannot access another user's namespace.

## Evidence

- Source code: https://github.com/cyharyanto/open_deep_research/blob/main/src/security/auth.py#L149-L156
- Python reference: https://docs.python.org/3/reference/simple_stmts.html#the-assert-statement
- Related Introspection issue: I-2

## What I Found

The thread and assistant hooks return explicit owner filters, but the store hook depends on an assertion. The Python reference states optimized mode emits no code for assert statements, which makes the check unsuitable for access control.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Raise an explicit LangGraph auth HTTP exception when the namespace owner does not match. | Small, direct, preserves current hook shape. | Requires confirming the preferred exception type for store hooks. |
| B | Return a deny filter or structured auth result if supported by the store hook API. | Aligns with framework semantics if available. | Needs API confirmation and may be less direct than raising. |

## Recommended Plan

1. Confirm the supported denial mechanism for LangGraph store auth hooks.
2. Replace the assertion with explicit denial that is active in all Python modes.
3. Add a unit test or integration-style auth test for matching and non-matching store namespaces.
4. Run the auth test plus a syntax/import check.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Store namespace mismatch fails without relying on assert.
- [ ] Test coverage proves cross-user namespace denial.
