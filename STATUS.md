# Status

## Public control plane

| Surface | State |
|---|---|
| Candidate and policy contracts | Implemented |
| SalienceLean receipt validation | Implemented |
| Whetstone paired-gate validation | Implemented |
| Backplane execution validation | Implemented |
| Fail-closed admission | Implemented |
| Atomic baseline adoption | Implemented |
| CLI and HTTP service | Implemented |
| Product site | Implemented |
| Unit and HTTP tests | Passing locally |

## Evidence classes

- `evidence/reference_cycle/` is a public controller fixture. It proves Foundry
  state transitions, veto handling, signing, execution, and adoption—not neural
  performance.
- Local GPU evidence is produced into ignored `private_evidence/` first. Only a
  publication-audited, path-free receipt may be copied into public evidence.
- A GPU cycle is not called closed until Whetstone reports zero regressions,
  Foundry issues `PASS`, Backplane executes the admitted card with GPU evidence,
  and the adoption receipt names that candidate as the next baseline.

## Known boundary

Foundry verifies receipt structure, hashes, declared identities, and admission
policy. Trust still terminates in the independent authorities that issued those
receipts and in the integrity of the machines executing them.
