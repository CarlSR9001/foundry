# Local GPU cycle — 2026-07-25

This directory is the publication-safe receipt set for one real governed
capability cycle. The model, adapter, prompts, raw outputs, system prompt,
operator term, signing key, and absolute local paths remain private. Their
identities are committed by SHA-256 where the public chain needs them.

## Observed result

| Stage | Negative control | Governed candidate |
|---|---:|---:|
| Whetstone paired gate | `BLOCK` — 18 gains, 18 regressions, 2 ties | `PASS` — 18 gains, 0 regressions, 20 ties |
| SalienceLean | machine-checked continuity-veto receipt | machine-checked continuity-veto receipt |
| Foundry admission | `BLOCK` | `PASS` |
| Backplane execution | not attempted | completed on a local NVIDIA GeForce RTX 5060 |
| Baseline transition | none | `ADOPTED` as `semantic.global-anchor-secure-v1` |

The strict typed-envelope parser passed a fixed 1,280-case attack corpus with
zero escapes. The source-bound Backplane execution used commit
`994edeb2817cde0e3c45e93f7ea38dc7aee991cf`, completed in 6.391 seconds
under its declared 30-second card budget, reported a 2,771,782,656-byte GPU
allocation, and reproduced the frozen Whetstone target output.

## What this proves

For this one base model, private adapter, seed, router, 38-item paired cohort,
and live target replay:

1. globally enabling the weight-only candidate caused retained-behavior
   regressions and was blocked;
2. routing the same adapter through an exact caller-owned envelope preserved
   all 18 retained probes and passed;
3. the exact admitted system executed as a signed Backplane card; and
4. Foundry recorded that deployment as the next explicit baseline.

It does not prove broad autonomy, recursive self-improvement, AGI, universal
safety, or improvement outside the declared cohort and formal obligation.

Run `python scripts/verify_gpu_cycle.py` from the repository root to recompute
the public document commitments and cross-product identity links.
