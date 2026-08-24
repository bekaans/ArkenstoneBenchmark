from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fair_benchmark import CANDIDATES, audit_patch, blind_alias, load_candidates, preregister, render_report, validate_records, validate_reviews


HASHES = ("a" * 64, "b" * 64, "c" * 64)


def candidate_config() -> dict[str, object]:
    base, normal, blueprint = HASHES
    return {"version": 1, "candidates": [
        {"id": "normal_agent", "agent": "agent", "model": "model", "model_version": "1", "effort": "high", "workflow_version": "no-project-workflow-skill", "base_prompt_profile_sha256": base, "workflow_profile_sha256": normal, "tool_profile_sha256": base},
        {"id": "arkenstone_blueprint", "agent": "agent", "model": "model", "model_version": "1", "effort": "high", "workflow_version": "arkenstone-blueprint-v1", "base_prompt_profile_sha256": base, "workflow_profile_sha256": blueprint, "tool_profile_sha256": base},
    ]}


class FairBenchmarkTests(unittest.TestCase):
    def test_preregistration_is_paired_and_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); config = root / "config.json"
            config.write_text(json.dumps(candidate_config()), encoding="utf-8")
            manifest = ROOT / "tasks.json"
            first = preregister(manifest, config, "a" * 40, 2, 7)
            self.assertEqual(first, preregister(manifest, config, "a" * 40, 2, 7))
            for offset in range(0, len(first["trials"]), 2):
                self.assertEqual({trial["candidate_id"] for trial in first["trials"][offset:offset + 2]}, set(CANDIDATES))

    def test_config_rejects_changed_model(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "config.json"; value = candidate_config()
            value["candidates"][1]["model"] = "other-model"
            path.write_text(json.dumps(value), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must match"):
                load_candidates(path)

    def test_patch_audit_and_blinding_controls(self) -> None:
        audit = audit_patch(["src/a.py", "other.py"], ["src/a.py"], 'key = "sk_12345678901234567890"')
        self.assertFalse(audit["security_passed"])
        self.assertFalse(audit["plan_adherence_passed"])
        alias = blind_alias("run-1", "normal_agent", "salt")
        reviews = [{"run_id": "run-1", "blind_alias": alias, "reviewer_id": "a", "maintainability": 2, "plan_adherence": 2, "notes": "ok"}]
        self.assertTrue(validate_reviews(reviews))

    def test_records_are_covered_and_report_has_no_winner(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); config = root / "config.json"; config.write_text(json.dumps(candidate_config()), encoding="utf-8")
            plan = preregister(ROOT / "tasks.json", config, "a" * 40, 1, 2)
            records = []
            for trial in plan["trials"]:
                records.append({"run_id": f"{trial['candidate_id']}-{trial['task_id']}", **{key: trial[key] for key in ("candidate_id", "task_id", "repeat")}, "status": "completed", "duration_seconds": 1.0, "retry_count": 0, "visible_gate_passed": True, "hidden_gate_passed": True, "security_gate_passed": True, "maintenance_gate_passed": True, "plan_adherence_passed": True, "scope_violations": 0, "unresolved_risks": 0, "primary_input_tokens": 10, "primary_output_tokens": 5, "delegated_input_tokens": 0, "delegated_output_tokens": 0, "primary_cost_usd": 0.01, "delegated_cost_usd": 0.0, "cost_source": "metered_api", "diff_sha256": "d" * 64})
            self.assertEqual(validate_records(records, plan), [])
            self.assertIn("No composite score or winner", render_report(records))


if __name__ == "__main__":
    unittest.main()
