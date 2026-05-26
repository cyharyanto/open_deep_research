# Reconcile final report sources

Linked Introspection issue: I-4

## Problem

Final citations are accepted from free-text generation without checking whether they came from gathered research.

## Recommended change

Extract gathered source URLs from compressed/raw notes, extract final report URLs, compare them before returning the report, and surface missing or unsupported source references with a lightweight repair or warning path.

## Verification

Cover reports with all gathered sources, invented final URLs, missing required citations, and duplicate URL numbering; avoid adding a heavyweight claim-verification system in this PR.
