# CyberElf Foundry

**The fail-closed control plane for bounded model capability changes.**

Foundry sits between a candidate intervention and production. It accepts
content-addressed evidence from three independent authorities:

- **SalienceLean** for declared formal obligations;
- **Whetstone** for paired empirical promotion evidence;
- **Backplane** for signed deployment and execution receipts.

It issues a `PASS` only when every required identity and veto clears. A passing
candidate can then be recorded as the next explicit baseline. A failed or
missing receipt blocks adoption; scores from one authority never compensate for
a veto from another.

The product site and interactive control-surface demo are intended for
`foundry.cyberelf.link`.

## What this repository contains

- Strict candidate, policy, deployment, admission, and adoption contracts.
- Independent hash and semantic validation for SalienceLean, Whetstone, and
  Backplane receipts.
- A fail-closed decision engine.
- Atomic baseline state updates plus an append-only adoption history.
- A CLI and bounded same-origin HTTP API.
- A polished public control-surface demo with explicit BLOCK and closure paths.
- Tests for receipt tampering, identity substitution, regression vetoes,
  missing formal obligations, GPU provenance, and adoption.
- A publication-audited local GPU cycle in `evidence/gpu_cycle_20260725/`:
  the weight-only negative control remained `BLOCK` at 18 gains / 18
  regressions, while the strict-envelope system reached 18 / 0, executed in
  Backplane, and was recorded as the next baseline.

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[test]"
pytest -q
foundry serve --port 8787
```

Build the product site:

```powershell
Set-Location app
npm.cmd install
npm.cmd run build
Set-Location ..
foundry serve --port 8787
```

Then open `http://127.0.0.1:8787`.

Verify the public GPU evidence and every cross-product identity link:

```powershell
python scripts\verify_gpu_cycle.py
```

## Admission

```powershell
foundry decide `
  --candidate candidate.json `
  --formal continuity-proof.json `
  --empirical whetstone-gate.json `
  --policy policy.json `
  --output admission.json
```

`decide` returns exit code `0` for `PASS` and `2` for `BLOCK`.

## Adoption

```powershell
foundry adopt `
  --decision admission.json `
  --deployment deployment.json `
  --backplane-receipt execution.json `
  --state work\baseline.json `
  --history work\adoptions.jsonl `
  --output adoption.json
```

Adoption requires the exact passing candidate, Foundry decision, Backplane
package, assigned card, stack digest, and successful execution receipt to agree.
GPU deployments additionally require a GPU memory measurement in the Backplane
receipt.

## Claim boundary

Foundry demonstrates a narrow, operationally useful chain:

> A specified intervention cleared specified formal and empirical gates, the
> same artifact executed under a governed runtime, and that deployment became
> the next explicit baseline.

It does **not** claim AGI, recursive self-improvement, autonomous theorem
discovery, universal model correctness, or improvement outside the declared
cohort and obligations. See [docs/PRODUCT_BOUNDARY.md](docs/PRODUCT_BOUNDARY.md).

## License

AGPL-3.0-or-later for the public core, with commercial licensing available from
CyberElf Labs. Contact [justin@cyberelf.link](mailto:justin@cyberelf.link).
