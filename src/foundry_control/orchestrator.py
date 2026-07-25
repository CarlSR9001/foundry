"""Fail-closed decision and baseline-adoption state transitions."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Iterable, Mapping

from .canonical import seal, sha256_value, verify_seal
from .models import CandidateManifest, DeploymentManifest, FoundryPolicy
from .verify import (
    verify_backplane_execution,
    verify_saliencelean_receipt,
    verify_whetstone_gate,
)


def decide(
    candidate: CandidateManifest | Mapping[str, Any],
    formal_receipts: Iterable[Mapping[str, Any]],
    empirical_receipt: Mapping[str, Any],
    policy: FoundryPolicy | Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    candidate_model = (
        candidate
        if isinstance(candidate, CandidateManifest)
        else CandidateManifest.model_validate(candidate)
    )
    policy_model = (
        policy
        if isinstance(policy, FoundryPolicy)
        else FoundryPolicy.model_validate(policy or {})
    )
    by_id: dict[str, list[Mapping[str, Any]]] = {}
    for receipt in formal_receipts:
        obligation = receipt.get("obligation")
        obligation_id = obligation.get("obligation_id") if isinstance(obligation, Mapping) else None
        if isinstance(obligation_id, str):
            by_id.setdefault(obligation_id, []).append(receipt)

    formal_checks: list[dict[str, Any]] = []
    reasons: list[str] = []
    for obligation_id in candidate_model.required_formal_obligations:
        matches = by_id.get(obligation_id, [])
        if len(matches) != 1:
            check = {
                "valid": False,
                "reasons": [
                    "formal_obligation_missing"
                    if not matches
                    else "formal_obligation_ambiguous"
                ],
                "obligation_id": obligation_id,
                "source_sha256": None,
                "receipt_sha256": None,
                "theorem": None,
                "claim_boundary": None,
            }
        else:
            check = verify_saliencelean_receipt(
                matches[0],
                expected_obligation_id=obligation_id,
                require_machine_checked=policy_model.require_machine_checked_formal,
            )
        formal_checks.append(check)
        reasons.extend(check["reasons"])
    unexpected = sorted(set(by_id) - set(candidate_model.required_formal_obligations))
    if unexpected:
        reasons.append("undeclared_formal_receipt")

    empirical_check = verify_whetstone_gate(
        empirical_receipt,
        candidate_model,
        policy_model,
    )
    reasons.extend(empirical_check["reasons"])
    verdict = "PASS" if not reasons else "BLOCK"
    body = {
        "schema_version": "1.0",
        "receipt_kind": "foundry-admission",
        "verdict": verdict,
        "candidate": candidate_model.model_dump(mode="json"),
        "candidate_manifest_sha256": sha256_value(
            candidate_model.model_dump(mode="json")
        ),
        "policy": policy_model.model_dump(mode="json"),
        "formal_checks": formal_checks,
        "empirical_check": empirical_check,
        "reasons": list(dict.fromkeys(reasons))
        if reasons
        else [
            "all required formal obligations and the paired empirical gate cleared"
        ],
        "authority_boundary": {
            "saliencelean": "proves only the declared formal obligations",
            "whetstone": "judges only the declared paired evaluation cohort",
            "foundry": "combines vetoes; it does not manufacture either verdict",
            "backplane": "is not authorized until this receipt is PASS",
        },
    }
    return seal(body)


def verify_decision(raw: Mapping[str, Any]) -> dict[str, Any]:
    integrity = verify_seal(raw)
    reasons: list[str] = []
    if not integrity["valid"]:
        reasons.append("foundry_decision_hash_mismatch")
    if raw.get("receipt_kind") != "foundry-admission":
        reasons.append("foundry_decision_kind_mismatch")
    if raw.get("verdict") not in {"PASS", "BLOCK"}:
        reasons.append("foundry_decision_verdict_invalid")
    return {
        **integrity,
        "verdict": raw.get("verdict"),
        "candidate_id": (raw.get("candidate") or {}).get("candidate_id"),
        "reasons": reasons,
    }


def _write_json_atomic(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(value, handle, indent=2, sort_keys=True, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, path)
    finally:
        if os.path.exists(temporary_name):
            os.unlink(temporary_name)


def record_adoption(
    decision: Mapping[str, Any],
    deployment: DeploymentManifest | Mapping[str, Any],
    backplane_receipt: Mapping[str, Any],
    *,
    state_path: str | Path,
    history_path: str | Path | None = None,
) -> dict[str, Any]:
    decision_check = verify_decision(decision)
    deployment_model = (
        deployment
        if isinstance(deployment, DeploymentManifest)
        else DeploymentManifest.model_validate(deployment)
    )
    backplane_check = verify_backplane_execution(backplane_receipt)
    candidate = decision.get("candidate") if isinstance(decision.get("candidate"), Mapping) else {}
    reasons = list(decision_check["reasons"]) + list(backplane_check["reasons"])
    if decision.get("verdict") != "PASS":
        reasons.append("adoption_requires_pass_decision")
    if deployment_model.foundry_decision_sha256 != decision.get("receipt_sha256"):
        reasons.append("deployment_decision_identity_mismatch")
    if deployment_model.candidate_id != candidate.get("candidate_id"):
        reasons.append("deployment_candidate_identity_mismatch")
    if deployment_model.candidate_artifact_sha256 != candidate.get("artifact_sha256"):
        reasons.append("deployment_artifact_identity_mismatch")
    if deployment_model.expected_stack_digest_sha256 != backplane_receipt.get(
        "stack_digest_sha256"
    ):
        reasons.append("backplane_stack_digest_mismatch")
    stack = backplane_receipt.get("card_stack") or []
    if deployment_model.backplane_card_id not in stack:
        reasons.append("promoted_card_missing_from_execution")
    if (
        deployment_model.deployment_class in {"local-gpu", "remote-gpu"}
        and not isinstance(backplane_receipt.get("gpu_memory_bytes"), int)
    ):
        reasons.append("gpu_deployment_receipt_missing_memory_measurement")
    if reasons:
        raise ValueError("adoption blocked: " + ", ".join(dict.fromkeys(reasons)))

    state_file = Path(state_path)
    previous: dict[str, Any] | None = None
    if state_file.exists():
        previous = json.loads(state_file.read_text(encoding="utf-8"))
    previous_baseline = (
        previous.get("current_baseline_id")
        if isinstance(previous, Mapping)
        else candidate.get("baseline_id")
    )
    body = {
        "schema_version": "1.0",
        "receipt_kind": "foundry-adoption",
        "verdict": "ADOPTED",
        "previous_baseline_id": previous_baseline,
        "current_baseline_id": candidate["candidate_id"],
        "current_artifact_sha256": candidate["artifact_sha256"],
        "foundry_decision_sha256": decision["receipt_sha256"],
        "backplane_execution_sha256": backplane_check["source_sha256"],
        "backplane_package_sha256": deployment_model.backplane_package_sha256,
        "backplane_stack_digest_sha256": deployment_model.expected_stack_digest_sha256,
        "backplane_card_id": deployment_model.backplane_card_id,
        "deployment_class": deployment_model.deployment_class,
    }
    adoption = seal(body)
    state = {
        "schema_version": "1.0",
        "current_baseline_id": adoption["current_baseline_id"],
        "current_artifact_sha256": adoption["current_artifact_sha256"],
        "adoption_receipt_sha256": adoption["receipt_sha256"],
        "previous_baseline_id": previous_baseline,
    }
    _write_json_atomic(state_file, state)
    if history_path is not None:
        history_file = Path(history_path)
        history_file.parent.mkdir(parents=True, exist_ok=True)
        with history_file.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(adoption, sort_keys=True, ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
    return adoption


def verify_adoption_receipt(raw: Mapping[str, Any]) -> dict[str, Any]:
    integrity = verify_seal(raw)
    reasons: list[str] = []
    if not integrity["valid"]:
        reasons.append("adoption_receipt_hash_mismatch")
    if raw.get("receipt_kind") != "foundry-adoption":
        reasons.append("adoption_receipt_kind_mismatch")
    if raw.get("verdict") != "ADOPTED":
        reasons.append("adoption_verdict_invalid")
    if raw.get("current_baseline_id") == raw.get("previous_baseline_id"):
        reasons.append("adoption_did_not_advance_baseline")
    return {**integrity, "reasons": reasons, "valid": not reasons}
