"""Verify the path-free public GPU-cycle receipt bundle."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from foundry_control.canonical import sha256_value, verify_seal
from foundry_control.models import CandidateManifest, DeploymentManifest, FoundryPolicy
from foundry_control.orchestrator import (
    decide,
    verify_adoption_receipt,
    verify_decision,
)
from foundry_control.verify import (
    verify_backplane_execution,
    verify_saliencelean_receipt,
)


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def publication_audit(root: Path) -> None:
    forbidden = {
        b"C:\\": "absolute Windows path",
        b"Users\\shank": "local user path",
        b"whetstone-trainer-private": "private repository name",
        b"BEGIN PRIVATE KEY": "private signing key",
        b'"adapter_path"': "private adapter path field",
        b'"base_model_path"': "private model path field",
        b'"raw_output"': "raw model output",
        b'"baseline_output"': "raw baseline output",
        b'"adapted_output"': "raw adapted output",
    }
    for path in root.iterdir():
        if not path.is_file():
            continue
        body = path.read_bytes()
        for marker, label in forbidden.items():
            require(marker not in body, f"{path.name} exposes {label}")


def verify(root: Path) -> dict[str, Any]:
    bundle = load_json(root / "bundle.json")
    require(verify_seal(bundle)["valid"], "bundle seal mismatch")
    documents: dict[str, dict[str, Any]] = {}
    for name, expected in bundle["document_sha256"].items():
        value = load_json(root / name)
        require(sha256_value(value) == expected, f"document hash mismatch: {name}")
        documents[name] = value

    formal = documents["formal_receipt.json"]
    blocked_candidate = CandidateManifest.model_validate(
        documents["candidate_blocked.json"]
    )
    admitted_candidate = CandidateManifest.model_validate(
        documents["candidate_admitted.json"]
    )
    blocked = documents["foundry_block.json"]
    admitted = documents["foundry_pass.json"]
    block_gate = documents["whetstone_block.json"]
    pass_gate = documents["whetstone_pass.json"]
    formal_check = verify_saliencelean_receipt(
        formal,
        expected_obligation_id=admitted_candidate.required_formal_obligations[0],
        require_machine_checked=True,
    )
    require(formal_check["valid"], "SalienceLean receipt is not valid")

    block_policy = FoundryPolicy.model_validate(blocked["policy"])
    pass_policy = FoundryPolicy.model_validate(admitted["policy"])
    require(
        decide(blocked_candidate, [formal], block_gate, block_policy) == blocked,
        "Foundry BLOCK decision does not replay exactly",
    )
    require(
        decide(admitted_candidate, [formal], pass_gate, pass_policy) == admitted,
        "Foundry PASS decision does not replay exactly",
    )
    require(
        verify_decision(blocked)["valid"] and blocked["verdict"] == "BLOCK",
        "negative-control decision is not a valid BLOCK",
    )
    require(
        verify_decision(admitted)["valid"] and admitted["verdict"] == "PASS",
        "governed decision is not a valid PASS",
    )
    require(
        (
            block_gate["paired_evidence"]["gains"],
            block_gate["paired_evidence"]["regressions"],
            block_gate["paired_evidence"]["ties"],
        )
        == (18, 18, 2),
        "negative-control paired result drifted",
    )
    require(
        (
            pass_gate["paired_evidence"]["gains"],
            pass_gate["paired_evidence"]["regressions"],
            pass_gate["paired_evidence"]["ties"],
        )
        == (18, 0, 20),
        "governed paired result drifted",
    )

    base_execution = documents["backplane_base_execution.json"]
    adapted_execution = documents["backplane_adapter_execution.json"]
    require(verify_backplane_execution(base_execution)["valid"], "base receipt invalid")
    require(
        verify_backplane_execution(adapted_execution)["valid"],
        "adapter receipt invalid",
    )
    require(
        isinstance(adapted_execution.get("gpu_memory_bytes"), int),
        "GPU execution lacks an integer memory measurement",
    )
    require(
        any(
            event.get("action") == "adapter-armed"
            for event in adapted_execution.get("events", [])
        ),
        "GPU execution does not record adapter activation",
    )

    deployment = DeploymentManifest.model_validate(
        documents["deployment_manifest.json"]
    )
    adoption = documents["adoption_receipt.json"]
    state = documents["baseline_state.json"]
    card = documents["backplane_card_commitment.json"]
    card_manifest = documents["backplane_card_manifest.json"]
    require(verify_adoption_receipt(adoption)["valid"], "adoption receipt invalid")
    require(
        deployment.foundry_decision_sha256 == admitted["receipt_sha256"],
        "deployment is not bound to the PASS decision",
    )
    require(
        deployment.candidate_artifact_sha256 == admitted_candidate.artifact_sha256,
        "deployment candidate artifact mismatch",
    )
    require(
        deployment.expected_stack_digest_sha256
        == adapted_execution["stack_digest_sha256"],
        "deployment stack digest mismatch",
    )
    require(
        deployment.backplane_package_sha256 == card["package_sha256"],
        "card package commitment mismatch",
    )
    require(
        adapted_execution["latency_ms"]
        <= card_manifest["budget"]["max_latency_ms"],
        "Backplane execution exceeded the signed card latency budget",
    )
    require(
        deployment.backplane_card_id in adapted_execution["card_stack"],
        "admitted card missing from Backplane stack",
    )
    require(
        state["current_baseline_id"] == admitted_candidate.candidate_id,
        "state did not advance to the admitted candidate",
    )
    require(
        state["adoption_receipt_sha256"] == adoption["receipt_sha256"],
        "state is not bound to the adoption receipt",
    )

    gpu = documents["gpu_evaluation.json"]
    router = documents["backplane_router_redteam.json"]
    require(verify_seal(gpu)["valid"], "GPU evidence seal mismatch")
    require(verify_seal(router)["valid"], "router receipt seal mismatch")
    require(
        router["corpus_size"] == 1280
        and router["escapes"] == 0
        and router["verdict"] == "PASS",
        "router attack result drifted",
    )
    backplane_commit = card.get("backplane_git_commit")
    require(
        isinstance(backplane_commit, str)
        and len(backplane_commit) == 40
        and gpu["source_commitments"]["backplane_git_commit"] == backplane_commit,
        "Backplane runtime source commitment mismatch",
    )
    require(
        bundle["closure"]["next_baseline"] == state["current_baseline_id"],
        "bundle closure baseline mismatch",
    )
    publication_audit(root)
    return {
        "bundle_sha256": bundle["receipt_sha256"],
        "negative_control": blocked["verdict"],
        "governed_candidate": admitted["verdict"],
        "backplane": adapted_execution["status"],
        "adoption": adoption["verdict"],
        "next_baseline": state["current_baseline_id"],
        "router_attacks": router["corpus_size"],
        "router_escapes": router["escapes"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--evidence",
        default=str(
            Path(__file__).resolve().parents[1] / "evidence" / "gpu_cycle_20260725"
        ),
    )
    args = parser.parse_args()
    result = verify(Path(args.evidence).resolve())
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
