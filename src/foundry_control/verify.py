"""Independent checks for the three evidence authorities."""

from __future__ import annotations

from typing import Any, Mapping

from .canonical import sha256_value, verify_seal
from .models import CandidateManifest, FoundryPolicy


def verify_saliencelean_receipt(
    raw: Mapping[str, Any],
    *,
    expected_obligation_id: str | None = None,
    require_machine_checked: bool = True,
) -> dict[str, Any]:
    integrity = verify_seal(raw)
    obligation = raw.get("obligation") if isinstance(raw.get("obligation"), Mapping) else {}
    obligation_id = obligation.get("obligation_id")
    reasons: list[str] = []
    if not integrity["valid"]:
        reasons.append("formal_receipt_hash_mismatch")
    if raw.get("receipt_kind") != "saliencelean-proof":
        reasons.append("formal_receipt_kind_mismatch")
    if raw.get("verdict") != "PASS":
        reasons.append("formal_verdict_not_pass")
    if require_machine_checked and raw.get("diagnostic") != "machine_checked":
        reasons.append("formal_receipt_not_machine_checked")
    compiler = raw.get("compiler")
    if require_machine_checked and (
        not isinstance(compiler, Mapping)
        or compiler.get("exit_code") != 0
        or compiler.get("timed_out") is not False
    ):
        reasons.append("formal_compiler_not_clean")
    if raw.get("unknown_axioms"):
        reasons.append("formal_unknown_axiom")
    if expected_obligation_id is not None and obligation_id != expected_obligation_id:
        reasons.append("formal_obligation_identity_mismatch")
    return {
        "valid": not reasons,
        "reasons": reasons,
        "obligation_id": obligation_id,
        "source_sha256": sha256_value(raw),
        "receipt_sha256": raw.get("receipt_sha256"),
        "theorem": raw.get("theorem"),
        "claim_boundary": raw.get("claim_boundary"),
    }


def verify_whetstone_gate(
    raw: Mapping[str, Any],
    candidate: CandidateManifest,
    policy: FoundryPolicy | Mapping[str, Any],
) -> dict[str, Any]:
    policy = (
        policy
        if isinstance(policy, FoundryPolicy)
        else FoundryPolicy.model_validate(policy)
    )
    reasons: list[str] = []
    systems = raw.get("systems")
    evidence = raw.get("paired_evidence")
    retained = raw.get("retained_probe")
    gate_policy = raw.get("policy")
    grade_runs = raw.get("grade_runs")
    if raw.get("verdict") != "PASS":
        reasons.append("empirical_verdict_not_pass")
    if not isinstance(systems, Mapping):
        reasons.append("empirical_system_identities_missing")
    else:
        if systems.get("baseline") != candidate.baseline_id:
            reasons.append("empirical_baseline_identity_mismatch")
        if systems.get("candidate") != candidate.candidate_id:
            reasons.append("empirical_candidate_identity_mismatch")
    if not isinstance(evidence, Mapping):
        reasons.append("paired_evidence_missing")
        gains = regressions = None
        p_value = None
    else:
        gains = evidence.get("gains")
        regressions = evidence.get("regressions")
        p_value = evidence.get("exact_mcnemar_two_sided_p")
        if not isinstance(gains, int) or gains < policy.minimum_clean_gains:
            reasons.append("insufficient_clean_gains")
        if policy.require_zero_regressions and regressions != 0:
            reasons.append("empirical_regression_veto")
        if not isinstance(p_value, (int, float)) or p_value > policy.confidence_alpha:
            reasons.append("empirical_confidence_not_met")
        if evidence.get("item_set_sha256") != candidate.evaluation_cohort_sha256:
            reasons.append("evaluation_cohort_identity_mismatch")
    if policy.require_retained_probe and (
        not isinstance(retained, Mapping) or retained.get("no_regression") is not True
    ):
        reasons.append("retained_probe_missing_or_regressed")
    if isinstance(gate_policy, Mapping):
        alpha = gate_policy.get("confidence_alpha")
        if isinstance(alpha, (int, float)) and alpha > policy.confidence_alpha:
            reasons.append("whetstone_policy_weaker_than_foundry")
    else:
        reasons.append("whetstone_policy_missing")
    candidate_run = grade_runs.get("candidate") if isinstance(grade_runs, Mapping) else None
    if not isinstance(candidate_run, Mapping):
        reasons.append("candidate_run_provenance_missing")
    else:
        if candidate_run.get("artifact_sha256") != candidate.artifact_sha256:
            reasons.append("candidate_artifact_identity_mismatch")
        if (
            policy.require_local_gpu_evidence
            and candidate_run.get("infrastructure") != "local_gpu"
        ):
            reasons.append("local_gpu_evidence_missing")
    return {
        "valid": not reasons,
        "reasons": reasons,
        "source_sha256": sha256_value(raw),
        "verdict": raw.get("verdict"),
        "gains": gains,
        "regressions": regressions,
        "p_value": p_value,
    }


def verify_backplane_execution(raw: Mapping[str, Any]) -> dict[str, Any]:
    reasons: list[str] = []
    if raw.get("schema_version") != "1.0":
        reasons.append("backplane_schema_mismatch")
    if raw.get("status") != "completed":
        reasons.append("backplane_execution_not_completed")
    stack = raw.get("card_stack")
    if not isinstance(stack, (list, tuple)) or not all(isinstance(item, str) for item in stack):
        reasons.append("backplane_card_stack_missing")
    for key in (
        "stack_digest_sha256",
        "request_digest_sha256",
        "response_digest_sha256",
    ):
        value = raw.get(key)
        if not isinstance(value, str) or len(value) != 64:
            reasons.append(f"{key}_missing")
    return {
        "valid": not reasons,
        "reasons": reasons,
        "source_sha256": sha256_value(raw),
        "gpu_memory_bytes": raw.get("gpu_memory_bytes"),
    }
