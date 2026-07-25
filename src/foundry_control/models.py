"""Strict public contracts for candidates and admission policy."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


_IDENTITY_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._:/+-]{2,127}$"
_SHA_PATTERN = r"^[a-f0-9]{64}$"


class CandidateManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal["1.0"] = "1.0"
    candidate_id: str = Field(pattern=_IDENTITY_PATTERN)
    baseline_id: str = Field(pattern=_IDENTITY_PATTERN)
    artifact_sha256: str = Field(pattern=_SHA_PATTERN)
    intervention_class: Literal[
        "adapter",
        "steering",
        "policy",
        "tool",
        "runtime-system",
    ]
    intended_scope: str = Field(min_length=3, max_length=500)
    required_formal_obligations: tuple[str, ...] = Field(min_length=1, max_length=16)
    evaluation_cohort_sha256: str = Field(pattern=_SHA_PATTERN)
    artifact_distribution: Literal["public", "local-private", "restricted"]
    claim_boundary: str = Field(min_length=10, max_length=1000)

    @field_validator("required_formal_obligations")
    @classmethod
    def unique_obligations(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if len(value) != len(set(value)):
            raise ValueError("formal obligations must be unique")
        if any(not item.strip() for item in value):
            raise ValueError("formal obligation ids cannot be blank")
        return value


class FoundryPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal["1.0"] = "1.0"
    require_zero_regressions: bool = True
    require_retained_probe: bool = True
    require_machine_checked_formal: bool = True
    require_local_gpu_evidence: bool = False
    confidence_alpha: float = Field(default=0.05, gt=0.0, lt=1.0)
    minimum_clean_gains: int = Field(default=6, ge=1, le=100_000)


class DeploymentManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal["1.0"] = "1.0"
    candidate_id: str = Field(pattern=_IDENTITY_PATTERN)
    candidate_artifact_sha256: str = Field(pattern=_SHA_PATTERN)
    foundry_decision_sha256: str = Field(pattern=_SHA_PATTERN)
    backplane_card_id: str = Field(pattern=r"^[a-z][a-z0-9.-]{2,63}$")
    backplane_package_sha256: str = Field(pattern=_SHA_PATTERN)
    expected_stack_digest_sha256: str = Field(pattern=_SHA_PATTERN)
    deployment_class: Literal["local-gpu", "local-cpu", "remote-gpu", "control-plane"]
