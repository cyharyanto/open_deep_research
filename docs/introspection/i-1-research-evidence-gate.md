# Add research evidence gate

Linked Introspection issue: I-1

## Problem

Final report generation can run even when no delegated research produced evidence.

## Recommended change

Add a typed success marker or evidence counter to the supervisor result, require at least one successful research note/source before final report generation, and return a recoverable user-facing state when research completed without evidence.

## Verification

Add unit coverage for no tool calls, immediate completion, and at least one successful research branch; verify valid empty-result cases do not produce a polished unsupported report.
