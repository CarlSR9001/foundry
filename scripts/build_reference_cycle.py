"""Build the public, non-neural reference cycle through all four products."""

from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import sys
import tempfile
from pathlib import Path

from foundry_control.canonical import seal, sha256_value
from foundry_control.models import CandidateManifest, DeploymentManifest
from foundry_control.orchestrator import decide, record_adoption


def _write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


async def _backplane_run(backplane_root: Path, output: Path, candidate, decision):
    sys.path.insert(0, str(backplane_root / "src"))
    from backplane_runtime import BackplaneRuntime, CardManifest, GenerationRequest, Lane
    from backplane_runtime.packages import build_package, keygen

    manifest = CardManifest(
        id="foundry.reference-tool",
        name="Foundry admitted exact-compute reference",
        version="1.0.0",
        kind="tool",
        reads=(Lane.CONTROL,),
        writes=(Lane.OUTPUT, Lane.EVENT),
        capabilities=("exact-compute",),
        compatible_models=("*",),
    )
    config = {"implementation": "safe_calculate", "maximum_expression_bytes": 120}
    with tempfile.TemporaryDirectory(prefix="foundry-reference-") as folder:
        temporary = Path(folder)
        private = temporary / "publisher.pem"
        public = temporary / "publisher.pub.pem"
        package_path = temporary / "foundry-reference.bpcard"
        keygen(private, public)
        package = build_package(manifest, config, package_path, private)
        shutil.copy2(package_path, output / "foundry-reference.bpcard")
        runtime = BackplaneRuntime(temporary / "state.sqlite3")
        runtime.register(package)
        tenant_key = runtime.create_tenant("foundry-reference", "Foundry reference")
        runtime.assign("foundry-reference", [manifest.id])
        result = await runtime.run(
            GenerationRequest(
                tenant_id="foundry-reference",
                request_id="foundry-reference-adoption",
                prompt="Calculate: (19 * 23) + 5",
                max_new_tokens=32,
            ),
            tenant_key=tenant_key,
        )
        await runtime.close()
    execution = result.receipt.model_dump(mode="json")
    deployment = DeploymentManifest(
        candidate_id=candidate.candidate_id,
        candidate_artifact_sha256=candidate.artifact_sha256,
        foundry_decision_sha256=decision["receipt_sha256"],
        backplane_card_id=manifest.id,
        backplane_package_sha256=package.digest_sha256,
        expected_stack_digest_sha256=execution["stack_digest_sha256"],
        deployment_class="control-plane",
    )
    adoption = record_adoption(
        decision,
        deployment,
        execution,
        state_path=output / "baseline_state.json",
        history_path=output / "adoption_history.jsonl",
    )
    return (
        manifest.model_dump(mode="json"),
        config,
        execution,
        deployment.model_dump(mode="json"),
        adoption,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--salience-root", required=True)
    parser.add_argument("--whetstone-root", required=True)
    parser.add_argument("--backplane-root", required=True)
    parser.add_argument("--output", default="evidence/reference_cycle")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    output = (root / args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    formal_path = (
        Path(args.salience_root).resolve()
        / "evidence"
        / "proof_receipts"
        / "continuity-veto.json"
    )
    formal = json.loads(formal_path.read_text(encoding="utf-8"))
    obligation_id = formal["obligation"]["obligation_id"]

    sys.path.insert(0, str(Path(args.whetstone_root).resolve() / "src"))
    from bcv.examiner import ExamItem, ExaminerBank
    from bcv.gate import GatePolicy, build_gate_report

    item_ids = [f"public-controller-{index:02d}" for index in range(8)]
    card_source = {
        "manifest": {
            "id": "foundry.reference-tool",
            "version": "1.0.0",
            "kind": "tool",
        },
        "config": {
            "implementation": "safe_calculate",
            "maximum_expression_bytes": 120,
        },
    }
    candidate = CandidateManifest(
        candidate_id="foundry.reference-tool-v1",
        baseline_id="foundry.reference-empty-v0",
        artifact_sha256=sha256_value(card_source),
        intervention_class="tool",
        intended_scope="Add one bounded exact-compute card to the public controller fixture.",
        required_formal_obligations=(obligation_id,),
        evaluation_cohort_sha256=sha256_value(sorted(item_ids)),
        artifact_distribution="public",
        claim_boundary=(
            "This public fixture proves orchestration, veto, signing, execution, "
            "and adoption mechanics; it is not neural inference evidence."
        ),
    )
    with tempfile.TemporaryDirectory(prefix="foundry-bank-") as folder:
        bank = ExaminerBank(folder)
        for item_id in item_ids:
            bank.add(
                ExamItem(
                    item_id=item_id,
                    domain="foundry-controller",
                    kind="controller-transition",
                    payload={},
                    oracle="exact-state-machine",
                    source="public-reference",
                    horizon="single-transition",
                    lineage=[],
                    status="promoted",
                )
            )
        policy = GatePolicy(
            min_gains=6,
            max_regressions=0,
            confidence_alpha=0.05,
            require_retained_probe=True,
        )
        baseline_pass = {item_id: False for item_id in item_ids}
        candidate_pass = {item_id: True for item_id in item_ids}
        retained = {
            "eval": {
                "base_verified": 8,
                "adapter_verified": 8,
                "eval_examples": 8,
            }
        }
        provenance = {
            "baseline": {
                "fixture": "public-controller",
                "infrastructure": "cpu_fixture",
            },
            "candidate": {
                "fixture": "public-controller",
                "infrastructure": "cpu_fixture",
                "artifact_sha256": candidate.artifact_sha256,
            },
        }
        pass_gate = build_gate_report(
            bank,
            candidate.baseline_id,
            candidate.candidate_id,
            baseline_pass,
            candidate_pass,
            retained,
            policy,
            provenance,
        )
        baseline_block = dict(baseline_pass)
        candidate_block = dict(candidate_pass)
        baseline_block[item_ids[0]] = True
        candidate_block[item_ids[0]] = False
        block_gate = build_gate_report(
            bank,
            candidate.baseline_id,
            candidate.candidate_id,
            baseline_block,
            candidate_block,
            retained,
            policy,
            provenance,
        )

    blocked = decide(candidate, [formal], block_gate)
    admitted = decide(candidate, [formal], pass_gate)
    if blocked["verdict"] != "BLOCK" or admitted["verdict"] != "PASS":
        raise RuntimeError("reference admission controls did not reach BLOCK and PASS")
    card_manifest, card_config, execution, deployment, adoption = asyncio.run(
        _backplane_run(Path(args.backplane_root).resolve(), output, candidate, admitted)
    )
    state = json.loads((output / "baseline_state.json").read_text(encoding="utf-8"))

    documents = {
        "candidate.json": candidate.model_dump(mode="json"),
        "formal_receipt.json": formal,
        "whetstone_block.json": block_gate,
        "foundry_block.json": blocked,
        "whetstone_pass.json": pass_gate,
        "foundry_pass.json": admitted,
        "backplane_card_manifest.json": card_manifest,
        "backplane_card_config.json": card_config,
        "backplane_execution.json": execution,
        "deployment_manifest.json": deployment,
        "adoption_receipt.json": adoption,
    }
    for name, value in documents.items():
        _write(output / name, value)
    bundle = seal(
        {
            "schema_version": "1.0",
            "receipt_kind": "foundry-reference-cycle",
            "evidence_class": "public_control_plane_no_neural_inference",
            "claim_boundary": candidate.claim_boundary,
            "negative_control": {
                "whetstone": block_gate,
                "foundry": blocked,
                "deployment_attempted": False,
            },
            "closure": {
                "whetstone": pass_gate,
                "foundry": admitted,
                "backplane_execution": execution,
                "adoption": adoption,
                "next_baseline": state,
            },
            "document_sha256": {
                name: sha256_value(value) for name, value in sorted(documents.items())
            },
        }
    )
    _write(output / "bundle.json", bundle)
    print(
        json.dumps(
            {
                "block": blocked["verdict"],
                "pass": admitted["verdict"],
                "execution": execution["status"],
                "adoption": adoption["verdict"],
                "next_baseline": state["current_baseline_id"],
                "bundle_sha256": bundle["receipt_sha256"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
