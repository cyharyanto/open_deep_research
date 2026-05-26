# Bound search tool fanout

Linked Introspection issue: I-2

## Problem

The Tavily tool can launch unbounded search and summarization work from one model tool call.

## Recommended change

Add configuration-backed caps for queries per call and total summarized URLs, reject or trim excessive requests with a clear tool message, and keep existing per-query result limits intact.

## Verification

Cover requests within the cap, above the cap, and high-duplicate result sets; verify the returned tool message is actionable to the researcher.
