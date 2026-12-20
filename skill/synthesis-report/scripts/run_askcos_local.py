"""Run ASKCOS Context Recommender through its local HTTP service."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests


DEFAULT_TARGET = Path(__file__).resolve().parents[3] / "results" / "ibuprofen"
DEFAULT_BASE_URL = "http://localhost:9100"


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8-sig") as handle:
        return json.load(handle)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-dir", type=Path, default=DEFAULT_TARGET)
    parser.add_argument(
        "--base-url",
        default=os.environ.get("ASKCOS_BASE_URL", DEFAULT_BASE_URL),
        help="Local ASKCOS origin (default: ASKCOS_BASE_URL or http://localhost:9100)",
    )
    parser.add_argument("--n-conditions", type=int, default=3)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--pause", type=float, default=0.1)
    args = parser.parse_args()

    target_dir = args.target_dir.resolve()
    raw_dir = target_dir / "raw"
    input_path = raw_dir / "route_reactions.json"
    output_path = raw_dir / "askcos_raw.json"
    status_path = raw_dir / "askcos_local_run_status.json"
    base_url = args.base_url.rstrip("/")
    health_url = base_url + "/health"
    endpoint = base_url + "/api/v2/condition/FP"
    started = datetime.now(timezone.utc).isoformat()

    status: dict[str, Any] = {
        "target": "ibuprofen",
        "base_url": base_url,
        "health_url": health_url,
        "endpoint": endpoint,
        "started_at_utc": started,
        "input_file": str(input_path),
        "output_file": str(output_path),
        "n_conditions": args.n_conditions,
    }

    try:
        health = requests.get(health_url, timeout=min(args.timeout, 10.0))
        health.raise_for_status()
        status["health_response"] = health.json() if health.content else None
    except (requests.RequestException, ValueError) as exc:
        status.update(
            {
                "status": "service_unavailable",
                "error": f"{type(exc).__name__}: {exc}",
                "finished_at_utc": datetime.now(timezone.utc).isoformat(),
            }
        )
        write_json(status_path, status)
        print(f"ASKCOS local service is unavailable at {health_url}: {exc}", file=sys.stderr)
        return 2

    reactions = read_json(input_path)
    if not isinstance(reactions, list) or not reactions:
        status.update(
            {
                "status": "invalid_input",
                "error": f"Expected a non-empty JSON list in {input_path}",
                "finished_at_utc": datetime.now(timezone.utc).isoformat(),
            }
        )
        write_json(status_path, status)
        print(status["error"], file=sys.stderr)
        return 2

    records = []
    failures = []
    for index, reaction in enumerate(reactions):
        reaction_id = reaction.get("unique_reaction_id")
        smiles = reaction.get("forward_reaction_smiles")
        if not reaction_id or not smiles:
            failures.append({"index": index, "error": "Missing reaction id or reaction SMILES"})
            continue

        payload = {"smiles": smiles, "n_conditions": args.n_conditions}
        try:
            response = requests.post(endpoint, json=payload, timeout=args.timeout)
            response.raise_for_status()
            candidates = response.json()
            if not isinstance(candidates, list):
                raise ValueError("ASKCOS response must be a JSON list")
            if not candidates:
                raise ValueError("ASKCOS returned an empty candidate list")
            records.append(
                {
                    "unique_reaction_id": reaction_id,
                    "forward_step": reaction.get("forward_step"),
                    "status": "real_inference",
                    "source": "local_docker",
                    "response": candidates,
                }
            )
        except (requests.RequestException, ValueError) as exc:
            failures.append(
                {
                    "unique_reaction_id": reaction_id,
                    "forward_step": reaction.get("forward_step"),
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
            print(f"Failed {reaction_id}: {exc}", file=sys.stderr)
        if args.pause > 0 and index + 1 < len(reactions):
            time.sleep(args.pause)

    status.update(
        {
            "status": "completed" if not failures else "partial",
            "requested_reactions": len(reactions),
            "successful_reactions": len(records),
            "failed_reactions": failures,
            "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        }
    )
    if records:
        write_json(output_path, records)
    write_json(status_path, status)
    print(json.dumps(status, ensure_ascii=False, indent=2))
    return 0 if records and not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
