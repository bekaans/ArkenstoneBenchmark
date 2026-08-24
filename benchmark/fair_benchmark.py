"""Preregister, validate, and report paired agent-workflow evaluations.

This program never invokes an agent, executes task commands, or creates a
worktree. An approved experiment operator supplies those isolated artifacts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


CANDIDATES = ("normal_agent", "arkenstone_blueprint")
PROFILE_FIELDS = ("base_prompt_profile_sha256", "workflow_profile_sha256", "tool_profile_sha256")
RECORD_FIELDS = {
    "run_id", "candidate_id", "task_id", "repeat", "status", "duration_seconds", "retry_count",
    "visible_gate_passed", "hidden_gate_passed", "security_gate_passed", "maintenance_gate_passed",
    "plan_adherence_passed", "scope_violations", "unresolved_risks", "primary_input_tokens",
    "primary_output_tokens", "delegated_input_tokens", "delegated_output_tokens", "primary_cost_usd",
    "delegated_cost_usd", "cost_source", "diff_sha256",
}


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected JSON object")
    return value


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _safe_relative(value: str, label: str) -> None:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{label} must be a project-relative path")


def load_tasks(path: Path) -> list[dict[str, Any]]:
    manifest = _read_json(path)
    tasks = manifest.get("tasks")
    if manifest.get("version") != 2 or not isinstance(tasks, list) or not tasks:
        raise ValueError("task manifest must be version 2 with non-empty tasks")
    required = {"id", "target", "prompt", "visible_gate", "hidden_gate", "allowed_paths", "security_expectations", "sustainability_expectations"}
    ids: set[str] = set()
    for task in tasks:
        if not isinstance(task, dict) or set(task) != required:
            raise ValueError("every task must use the closed task schema")
        if not all(isinstance(task[field], str) and task[field] for field in required - {"allowed_paths", "security_expectations", "sustainability_expectations"}):
            raise ValueError("task string fields must be non-empty")
        if task["id"] in ids:
            raise ValueError(f"duplicate task ID: {task['id']}")
        ids.add(task["id"])
        _safe_relative(task["target"], "target")
        for field in ("allowed_paths", "security_expectations", "sustainability_expectations"):
            if not isinstance(task[field], list) or not task[field] or not all(isinstance(item, str) and item for item in task[field]):
                raise ValueError(f"task.{field} must be a non-empty string list")
        for allowed_path in task["allowed_paths"]:
            _safe_relative(allowed_path, "allowed_paths")
    return tasks


def load_candidates(path: Path) -> list[dict[str, str]]:
    config = _read_json(path)
    candidates = config.get("candidates")
    fields = {"id", "agent", "model", "model_version", "effort", "workflow_version", *PROFILE_FIELDS}
    if config.get("version") != 1 or not isinstance(candidates, list) or len(candidates) != 2:
        raise ValueError("candidate config must contain exactly two version-1 candidates")
    by_id: dict[str, dict[str, str]] = {}
    for candidate in candidates:
        if not isinstance(candidate, dict) or set(candidate) != fields or not all(isinstance(candidate[field], str) and candidate[field] for field in fields):
            raise ValueError("candidate schema is invalid")
        if candidate["id"] not in CANDIDATES or candidate["id"] in by_id:
            raise ValueError("candidate IDs must be normal_agent and arkenstone_blueprint")
        if any(value.startswith("replace-with-") for value in candidate.values()):
            raise ValueError("candidate config has unresolved template values")
        if any(any(word in value.lower() for word in ("secret", "token", "shell", "approve")) for value in candidate.values()):
            raise ValueError("candidate config must not contain secrets or execution controls")
        for field in PROFILE_FIELDS:
            value = candidate[field]
            if len(value) != 64 or any(char not in "0123456789abcdef" for char in value.lower()):
                raise ValueError(f"{field} must be a SHA-256 digest")
        by_id[candidate["id"]] = candidate
    normal, blueprint = by_id["normal_agent"], by_id["arkenstone_blueprint"]
    fixed = ("agent", "model", "model_version", "effort", "base_prompt_profile_sha256", "tool_profile_sha256")
    if any(normal[field] != blueprint[field] for field in fixed):
        raise ValueError("agent, model, effort, base prompt, and tool profile must match")
    if normal["workflow_version"] == blueprint["workflow_version"] or normal["workflow_profile_sha256"] == blueprint["workflow_profile_sha256"]:
        raise ValueError("workflow version and workflow profile must differ")
    return [normal, blueprint]


def preregister(manifest: Path, config: Path, base_commit: str, repeats: int, seed: int) -> dict[str, Any]:
    if len(base_commit) != 40 or any(char not in "0123456789abcdef" for char in base_commit.lower()) or repeats < 1:
        raise ValueError("base commit must be a 40-character SHA-1 and repeats must be positive")
    tasks, candidates = load_tasks(manifest), load_candidates(config)
    pairs = [(task["id"], repeat) for task in tasks for repeat in range(1, repeats + 1)]
    rng = random.Random(seed)
    rng.shuffle(pairs)
    trials = []
    for task_id, repeat in pairs:
        order = [candidate["id"] for candidate in candidates]
        rng.shuffle(order)
        trials.extend({"sequence": len(trials) + 1, "candidate_id": candidate_id, "task_id": task_id, "repeat": repeat} for candidate_id in order)
    return {"protocol_version": "fair-agent-workflow-v1", "base_commit": base_commit, "task_manifest_sha256": _digest(manifest), "candidate_config_sha256": _digest(config), "seed": seed, "repeats": repeats, "candidates": candidates, "trials": trials}


def audit_patch(changed_paths: list[str], allowed_paths: list[str], diff_text: str, diff_check_output: str = "") -> dict[str, Any]:
    patterns = (r"\b(?:sk|rk|ghp)_[A-Za-z0-9_-]{16,}\b", r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----", r"(?i)(?:api[_-]?key|secret|password)\s*[:=]\s*['\"][^'\"]{8,}")
    import re
    out_of_scope = sorted(set(changed_paths) - set(allowed_paths))
    findings = [pattern for pattern in patterns if re.search(pattern, diff_text)]
    return {"out_of_scope_paths": out_of_scope, "secret_findings": findings, "whitespace_clean": not diff_check_output.strip(), "plan_adherence_passed": not out_of_scope and not diff_check_output.strip(), "security_passed": not findings}


def blind_alias(run_id: str, candidate_id: str, private_salt: str) -> str:
    return "submission-" + hashlib.sha256(f"{private_salt}:{run_id}:{candidate_id}".encode()).hexdigest()[:12]


def validate_reviews(reviews: list[dict[str, Any]]) -> list[str]:
    grouped: dict[str, set[str]] = defaultdict(set)
    errors: list[str] = []
    for review in reviews:
        if not isinstance(review, dict) or set(review) != {"run_id", "blind_alias", "reviewer_id", "maintainability", "plan_adherence", "notes"}:
            errors.append("invalid review schema")
            continue
        grouped[review["run_id"]].add(review["reviewer_id"])
        if review["maintainability"] not in {0, 1, 2} or review["plan_adherence"] not in {0, 1, 2}:
            errors.append(f"{review['run_id']}: rubric values must be 0, 1, or 2")
    errors.extend(f"{run_id}: requires two independent reviewers" for run_id, reviewers in grouped.items() if len(reviewers) < 2)
    return errors


def validate_records(records: list[dict[str, Any]], plan: dict[str, Any]) -> list[str]:
    expected = {(trial["candidate_id"], trial["task_id"], trial["repeat"]) for trial in plan["trials"]}
    actual: list[tuple[str, str, int]] = []
    errors: list[str] = []
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict) or set(record) != RECORD_FIELDS:
            errors.append(f"record {index}: closed schema violation")
            continue
        if record["status"] not in {"completed", "timeout", "invalid"} or record["cost_source"] not in {"provider_export", "metered_api", "unavailable"}:
            errors.append(f"record {index}: invalid status or cost source")
        if not isinstance(record["repeat"], int) or record["repeat"] < 1:
            errors.append(f"record {index}: invalid repeat")
        if record["cost_source"] == "unavailable" and any(record[field] is not None for field in ("primary_input_tokens", "primary_output_tokens", "delegated_input_tokens", "delegated_output_tokens", "primary_cost_usd", "delegated_cost_usd")):
            errors.append(f"record {index}: unavailable telemetry must be null")
        actual.append((record["candidate_id"], record["task_id"], record["repeat"]))
    if len(actual) != len(set(actual)):
        errors.append("duplicate candidate/task/repeat records")
    missing, unexpected = expected - set(actual), set(actual) - expected
    if missing:
        errors.append(f"missing preregistered trials: {len(missing)}")
    if unexpected:
        errors.append(f"unexpected trials: {len(unexpected)}")
    return errors


def render_report(records: list[dict[str, Any]]) -> str:
    lines = ["# Fair Agent Workflow Benchmark", "", "No composite score or winner is reported.", ""]
    for candidate_id in CANDIDATES:
        group = [record for record in records if record["candidate_id"] == candidate_id]
        completed = [record for record in group if record["status"] == "completed"]
        rate = lambda field: "unavailable" if not completed else f"{sum(record[field] is True for record in completed) / len(completed) * 100:.1f}%"
        duration = [record["duration_seconds"] for record in completed if isinstance(record["duration_seconds"], (int, float))]
        token_fields = ("primary_input_tokens", "primary_output_tokens", "delegated_input_tokens", "delegated_output_tokens")
        cost_fields = ("primary_cost_usd", "delegated_cost_usd")
        tokens = None if any(record[field] is None for record in group for field in token_fields) else sum(record[field] for record in group for field in token_fields)
        cost = None if any(record[field] is None for record in group for field in cost_fields) else sum(record[field] for record in group for field in cost_fields)
        lines.extend([f"## {candidate_id}", f"- Runs: {len(group)}; completed: {len(completed)}", f"- Correctness — visible: {rate('visible_gate_passed')}; hidden: {rate('hidden_gate_passed')}", f"- Security: {rate('security_gate_passed')}; maintainability: {rate('maintenance_gate_passed')}; plan adherence: {rate('plan_adherence_passed')}", f"- Median duration: {'unavailable' if not duration else f'{statistics.median(duration):.2f}s'}", f"- Tokens: {tokens if tokens is not None else 'unavailable'}; metered cost: {'unavailable' if cost is None else f'${cost:.6f}'}", ""])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan")
    plan.add_argument("--manifest", type=Path, default=Path(__file__).with_name("tasks.json")); plan.add_argument("--candidate-config", type=Path, required=True); plan.add_argument("--base-commit", required=True); plan.add_argument("--repeats", type=int, default=3); plan.add_argument("--seed", type=int, default=20260824); plan.add_argument("--output", type=Path, required=True)
    validate = commands.add_parser("validate"); validate.add_argument("--plan", type=Path, required=True); validate.add_argument("--records", type=Path, required=True)
    report = commands.add_parser("report"); report.add_argument("--plan", type=Path, required=True); report.add_argument("--records", type=Path, required=True); report.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "plan":
        args.output.write_text(json.dumps(preregister(args.manifest, args.candidate_config, args.base_commit, args.repeats, args.seed), indent=2) + "\n", encoding="utf-8"); return 0
    plan_document = _read_json(args.plan); records = [json.loads(line) for line in args.records.read_text(encoding="utf-8").splitlines() if line.strip()]
    errors = validate_records(records, plan_document)
    if errors:
        raise ValueError("; ".join(errors))
    if args.command == "report": args.output.write_text(render_report(records), encoding="utf-8")
    print("record coverage: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
