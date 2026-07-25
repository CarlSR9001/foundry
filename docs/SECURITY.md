# Security model

## Fail-closed inputs

- Pydantic contracts reject extra candidate and deployment fields.
- Formal receipts must be hash-valid, `PASS`, machine-checked, compiler-clean,
  and free of undeclared axioms.
- Whetstone receipts must name the exact baseline, candidate, artifact, and
  evaluation cohort.
- Required retained probes and zero-regression policy remain hard vetoes.
- Backplane execution must name the admitted card and exact stack digest.
- GPU deployments require an integer GPU memory measurement.

## Private boundaries

The public repository ignores `private_evidence/`, `secrets/`, private keys,
SQLite state, and local work directories. Model weights, adapters, prompts,
private exam contents, signing keys, and absolute local paths must stay outside
the public tree.

Candidate artifacts may be `local-private` or `restricted`. Their hash is enough
to bind evaluation and deployment without publishing the artifact.

## Remaining trust

Foundry does not independently reproduce Lean, model inference, or Backplane
execution. It verifies the issuer receipts and their relationships. Operators
must protect issuer environments, signing keys, private evaluation banks, and
the host running the admitted artifact.
