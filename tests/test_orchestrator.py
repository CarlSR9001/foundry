from __future__ import annotations

from copy import deepcopy

import pytest

from foundry_control.canonical import sha256_value
from foundry_control.models import DeploymentManifest, FoundryPolicy
from foundry_control.orchestrator import (
    decide,
    record_adoption,
    verify_adoption_receipt,
    verify_decision,
)


def test_pass_requires_both_noncollapsible_authorities(
    candidate, formal_receipt, empirical_gate
):
    decision = decide(candidate, [formal_receipt], empirical_gate)
    assert decision["verdict"] == "PASS"
    assert verify_decision(decision)["valid"]
    assert decision["formal_checks"][0]["valid"]
    assert decision["empirical_check"]["valid"]


def test_missing_formal_proof_blocks_even_when_empirical_gate_passes(
    candidate, empirical_gate
):
    decision = decide(candidate, [], empirical_gate)
    assert decision["verdict"] == "BLOCK"
    assert "formal_obligation_missing" in decision["reasons"]


def test_regression_blocks_even_when_formal_proof_passes(
    candidate, formal_receipt, empirical_gate
):
    empirical_gate["verdict"] = "BLOCK"
    empirical_gate["paired_evidence"]["gains"] = 7
    empirical_gate["paired_evidence"]["regressions"] = 1
    decision = decide(candidate, [formal_receipt], empirical_gate)
    assert decision["verdict"] == "BLOCK"
    assert "empirical_regression_veto" in decision["reasons"]


def test_candidate_artifact_substitution_blocks(
    candidate, formal_receipt, empirical_gate
):
    empirical_gate["grade_runs"]["candidate"]["artifact_sha256"] = "f" * 64
    decision = decide(candidate, [formal_receipt], empirical_gate)
    assert decision["verdict"] == "BLOCK"
    assert "candidate_artifact_identity_mismatch" in decision["reasons"]


def test_gpu_policy_requires_explicit_local_gpu_provenance(
    candidate, formal_receipt, empirical_gate
):
    empirical_gate["grade_runs"]["candidate"]["infrastructure"] = "fixture"
    decision = decide(
        candidate,
        [formal_receipt],
        empirical_gate,
        FoundryPolicy(require_local_gpu_evidence=True),
    )
    assert decision["verdict"] == "BLOCK"
    assert "local_gpu_evidence_missing" in decision["reasons"]


def test_pass_deploy_adopt_advances_the_next_baseline(
    tmp_path, candidate, formal_receipt, empirical_gate
):
    decision = decide(
        candidate,
        [formal_receipt],
        empirical_gate,
        FoundryPolicy(require_local_gpu_evidence=True),
    )
    stack_digest = "1" * 64
    deployment = DeploymentManifest(
        candidate_id=candidate.candidate_id,
        candidate_artifact_sha256=candidate.artifact_sha256,
        foundry_decision_sha256=decision["receipt_sha256"],
        backplane_card_id="foundry.adapter-v1",
        backplane_package_sha256="2" * 64,
        expected_stack_digest_sha256=stack_digest,
        deployment_class="local-gpu",
    )
    backplane = {
        "schema_version": "1.0",
        "receipt_id": "rcpt-test",
        "request_id": "req-test",
        "tenant_id": "foundry-test",
        "status": "completed",
        "backend": "transformers",
        "model": "local-model",
        "card_stack": ["foundry.adapter-v1"],
        "stack_digest_sha256": stack_digest,
        "request_digest_sha256": "3" * 64,
        "response_digest_sha256": "4" * 64,
        "latency_ms": 10.0,
        "queue_ms": 0.0,
        "batch_size": 1,
        "token_usage": {"input_tokens": 10, "output_tokens": 10},
        "gpu_memory_bytes": 1024,
        "events": [],
        "limitation_notes": [],
    }
    adoption = record_adoption(
        decision,
        deployment,
        backplane,
        state_path=tmp_path / "state.json",
        history_path=tmp_path / "history.jsonl",
    )
    assert verify_adoption_receipt(adoption)["valid"]
    assert adoption["current_baseline_id"] == candidate.candidate_id
    assert adoption["previous_baseline_id"] == candidate.baseline_id
    assert (tmp_path / "state.json").exists()
    assert len((tmp_path / "history.jsonl").read_text().splitlines()) == 1


def test_block_decision_cannot_reach_adoption(
    tmp_path, candidate, formal_receipt, empirical_gate
):
    blocked = decide(candidate, [], empirical_gate)
    deployment = {
        "candidate_id": candidate.candidate_id,
        "candidate_artifact_sha256": candidate.artifact_sha256,
        "foundry_decision_sha256": blocked["receipt_sha256"],
        "backplane_card_id": "foundry.adapter-v1",
        "backplane_package_sha256": "2" * 64,
        "expected_stack_digest_sha256": "1" * 64,
        "deployment_class": "control-plane",
    }
    backplane = {
        "schema_version": "1.0",
        "status": "completed",
        "card_stack": ["foundry.adapter-v1"],
        "stack_digest_sha256": "1" * 64,
        "request_digest_sha256": "3" * 64,
        "response_digest_sha256": "4" * 64,
    }
    with pytest.raises(ValueError, match="adoption_requires_pass_decision"):
        record_adoption(
            blocked,
            deployment,
            backplane,
            state_path=tmp_path / "state.json",
        )
    assert not (tmp_path / "state.json").exists()


def test_decision_hash_detects_mutation(candidate, formal_receipt, empirical_gate):
    decision = decide(candidate, [formal_receipt], empirical_gate)
    mutated = deepcopy(decision)
    mutated["verdict"] = "BLOCK"
    assert not verify_decision(mutated)["valid"]
