"""Command-line entrypoint for Foundry decisions and adoption."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .models import CandidateManifest, DeploymentManifest, FoundryPolicy
from .orchestrator import (
    decide,
    record_adoption,
    verify_adoption_receipt,
    verify_decision,
)
from .service import serve


def _load(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _write(path: str | Path | None, value: Any) -> None:
    text = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if path:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8", newline="\n")
    print(text, end="")


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="foundry",
        description="Compose formal, empirical, and deployment receipts without collapsing their authority.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    decision = sub.add_parser("decide", help="issue a fail-closed admission receipt")
    decision.add_argument("--candidate", required=True)
    decision.add_argument("--formal", action="append", default=[], required=True)
    decision.add_argument("--empirical", required=True)
    decision.add_argument("--policy")
    decision.add_argument("--output")

    verify = sub.add_parser("verify", help="verify a Foundry receipt hash and kind")
    verify.add_argument("receipt")

    adopt = sub.add_parser("adopt", help="record a PASS deployment as the next baseline")
    adopt.add_argument("--decision", required=True)
    adopt.add_argument("--deployment", required=True)
    adopt.add_argument("--backplane-receipt", required=True)
    adopt.add_argument("--state", required=True)
    adopt.add_argument("--history")
    adopt.add_argument("--output")

    server = sub.add_parser("serve", help="serve the API and built product site")
    server.add_argument("--host", default="127.0.0.1")
    server.add_argument("--port", default=8787, type=int)

    args = parser.parse_args()
    if args.command == "decide":
        candidate = CandidateManifest.model_validate(_load(args.candidate))
        policy = FoundryPolicy.model_validate(_load(args.policy) if args.policy else {})
        receipt = decide(
            candidate,
            [_load(path) for path in args.formal],
            _load(args.empirical),
            policy,
        )
        _write(args.output, receipt)
        return 0 if receipt["verdict"] == "PASS" else 2
    if args.command == "verify":
        receipt = _load(args.receipt)
        if receipt.get("receipt_kind") == "foundry-admission":
            result = verify_decision(receipt)
        elif receipt.get("receipt_kind") == "foundry-adoption":
            result = verify_adoption_receipt(receipt)
        else:
            result = {"valid": False, "reasons": ["unsupported_receipt_kind"]}
        _write(None, result)
        return 0 if result["valid"] else 2
    if args.command == "adopt":
        receipt = record_adoption(
            _load(args.decision),
            DeploymentManifest.model_validate(_load(args.deployment)),
            _load(args.backplane_receipt),
            state_path=args.state,
            history_path=args.history,
        )
        _write(args.output, receipt)
        return 0
    if args.command == "serve":
        serve(args.host, args.port)
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
