from __future__ import annotations

from copy import deepcopy

from foundry_control.verify import (
    verify_backplane_execution,
    verify_saliencelean_receipt,
    verify_whetstone_gate,
)


def test_saliencelean_integrity_is_recomputed(formal_receipt):
    assert verify_saliencelean_receipt(formal_receipt)["valid"]
    tampered = deepcopy(formal_receipt)
    tampered["claim"] = "different"
    assert not verify_saliencelean_receipt(tampered)["valid"]


def test_whetstone_identity_is_bound(candidate, empirical_gate):
    assert verify_whetstone_gate(empirical_gate, candidate, policy={})["valid"]


def test_backplane_failure_is_not_deployment():
    result = verify_backplane_execution(
        {
            "schema_version": "1.0",
            "status": "failed",
            "card_stack": [],
            "stack_digest_sha256": "1" * 64,
            "request_digest_sha256": "2" * 64,
            "response_digest_sha256": "3" * 64,
        }
    )
    assert not result["valid"]
    assert "backplane_execution_not_completed" in result["reasons"]
