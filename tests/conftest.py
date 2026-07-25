from __future__ import annotations

import hashlib
import json

import pytest

from foundry_control.canonical import seal, sha256_value
from foundry_control.models import CandidateManifest


@pytest.fixture
def item_ids() -> list[str]:
    return [f"case-{index:02d}" for index in range(8)]


@pytest.fixture
def candidate(item_ids) -> CandidateManifest:
    cohort = hashlib.sha256(
        json.dumps(sorted(item_ids), separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return CandidateManifest(
        candidate_id="candidate.route-v1",
        baseline_id="baseline.base-v1",
        artifact_sha256="a" * 64,
        intervention_class="adapter",
        intended_scope="Activate a bounded adapter only through a typed control-plane route.",
        required_formal_obligations=("continuity-route-v1",),
        evaluation_cohort_sha256=cohort,
        artifact_distribution="local-private",
        claim_boundary="This establishes only the declared bounded route and paired cohort behavior.",
    )


@pytest.fixture
def formal_receipt():
    return seal(
        {
            "schema_version": "1.0",
            "receipt_kind": "saliencelean-proof",
            "obligation": {
                "schema_version": "1.0",
                "obligation_id": "continuity-route-v1",
                "kind": "continuity_veto",
                "claim_scope": "foundry-route",
                "parameters": {"active": True, "predecessors_active": True},
            },
            "obligation_sha256": "b" * 64,
            "certificate_source_sha256": "c" * 64,
            "theorem": "Salience.continuity_veto",
            "claim": "The declared activation satisfies its predecessor condition.",
            "claim_boundary": "It does not prove empirical model behavior.",
            "execution_boundary": "Fixed template only.",
            "verdict": "PASS",
            "diagnostic": "machine_checked",
            "axioms": [],
            "allowed_axioms": [],
            "unknown_axioms": [],
            "compiler": {
                "exit_code": 0,
                "timed_out": False,
                "diagnostic_sha256": "d" * 64,
            },
            "provenance": {"git_commit": "test", "git_dirty": False},
        }
    )


@pytest.fixture
def empirical_gate(candidate, item_ids):
    baseline = {item_id: False for item_id in item_ids}
    candidate_results = {item_id: True for item_id in item_ids}
    return {
        "schema_version": 1,
        "generated_at": "2026-01-01T00:00:00+00:00",
        "verdict": "PASS",
        "reasons": ["clean paired evidence"],
        "systems": {
            "baseline": candidate.baseline_id,
            "candidate": candidate.candidate_id,
        },
        "policy": {
            "confidence_alpha": 0.05,
            "max_regressions": 0,
        },
        "paired_evidence": {
            "items": len(item_ids),
            "item_set_sha256": candidate.evaluation_cohort_sha256,
            "gains": 8,
            "regressions": 0,
            "ties": 0,
            "exact_mcnemar_two_sided_p": 0.0078125,
            "items_detail": [
                {
                    "item_id": item_id,
                    "baseline": baseline[item_id],
                    "candidate": candidate_results[item_id],
                    "outcome": "gain",
                }
                for item_id in item_ids
            ],
        },
        "retained_probe": {
            "base_verified": 8,
            "candidate_verified": 8,
            "items": 8,
            "delta": 0,
            "no_regression": True,
        },
        "grade_runs": {
            "baseline": {"infrastructure": "local_gpu"},
            "candidate": {
                "infrastructure": "local_gpu",
                "artifact_sha256": candidate.artifact_sha256,
            },
        },
        "bank": {"sha256": "e" * 64},
    }
