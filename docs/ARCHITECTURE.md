# Architecture

```text
failure / opportunity
        |
        v
candidate manifest -- artifact hash, scope, cohort, required obligations
        |
        +--------------------+
        |                    |
        v                    v
SalienceLean             Whetstone
formal receipt           paired empirical gate
        |                    |
        +---------+----------+
                  v
              Foundry
      identity binding + veto composition
             | PASS only
             v
            Backplane
 signed package + assigned stack + execution receipt
             |
             v
      adoption transaction
 candidate becomes the next explicit baseline
```

Formal and empirical evidence are deliberately non-collapsible. The formal lane
answers whether a declared invariant follows from a bounded formalization. The
empirical lane answers whether the candidate changed measured behavior without
regression on a frozen paired cohort. Neither answer substitutes for the other.

Foundry is a transaction coordinator, not an evaluator. It:

1. binds candidate, baseline, artifact, cohort, and obligation identities;
2. independently recomputes receipt hashes;
3. preserves all required vetoes;
4. issues a content-addressed admission receipt;
5. matches the admitted artifact to Backplane deployment;
6. atomically updates baseline state and appends an adoption receipt.
