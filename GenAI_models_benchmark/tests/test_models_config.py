"""Config integrity tests."""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parent.parent


class TestModelsConfig(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = yaml.safe_load((ROOT / "config" / "models.yaml").read_text(encoding="utf-8"))

    def test_ids_unique(self):
        ids = [m["id"] for m in self.cfg["models"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_15_target_models(self):
        # 15 target models: 8 LLM + 4 VLM + 3 ASR; Qwen3VL-4B is a separate skip record
        self.assertEqual(len(self.cfg["models"]), 15)
        cats = {}
        for m in self.cfg["models"]:
            cats[m["category"]] = cats.get(m["category"], 0) + 1
        self.assertEqual(cats, {"llm": 8, "vlm": 4, "asr": 3})

    def test_runnable_has_required_fields(self):
        for m in self.cfg["models"]:
            if m["status"] != "runnable":
                continue
            self.assertIn("runner", m)
            self.assertIn("category", m)
            self.assertIn("mtk_published", m)
            self.assertIn("known_issues", m)
            self.assertIn("deviations", m)
            if m["category"] in {"llm", "vlm"}:
                self.assertTrue(m.get("prompts"))
            if m["category"] == "asr":
                self.assertTrue(m.get("wav"))

    def test_pending_and_skip(self):
        pending = [m["id"] for m in self.cfg["models"] if m["status"] == "pending_redownload"]
        self.assertEqual(set(pending), set())
        runnable = [m["id"] for m in self.cfg["models"] if m["status"] == "runnable"]
        self.assertEqual(len(runnable), 15)
        skip = {s["id"] for s in self.cfg["skip_records"]}
        self.assertEqual(skip, {"qwen3vl-4b"})

    def test_no_pr2_vs_v26(self):
        cfg = yaml.safe_load((ROOT / "config" / "metrics.yaml").read_text(encoding="utf-8"))
        for metric in cfg["metrics"]:
            self.assertNotIn("pr2_vs_v26.0", str(metric))
        self.assertNotIn("pr2_vs_v26.0", str(cfg["thresholds"]))


if __name__ == "__main__":
    unittest.main()
