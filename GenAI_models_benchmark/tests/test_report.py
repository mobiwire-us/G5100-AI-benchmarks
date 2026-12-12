"""Report generation tests: markers must survive."""
import json
import tempfile
import unittest
from pathlib import Path

import sys
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_report import main as build_main  # noqa: E402


SAMPLE = {
    "qwen3vl-2b": {
        "category": "vlm",
        "answer_consistent": True,
        "not_like_for_like": False,
        "metrics": {
            "decode_tps": {"mean": 14.0, "min": 13.9, "max": 14.1, "delta_pct": -3.0},
            "prompt_tps": {"mean": 200.0, "min": 199.0, "max": 201.0, "delta_pct": 0.1},
            "vit_ms": {"mean": 503.4, "min": 502.5, "max": 504.2, "delta_pct": 17.0},
        },
    }
}


class TestReport(unittest.TestCase):
    def test_summary_preserves_markers(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "parsed.json"
            p.write_text(json.dumps(SAMPLE), encoding="utf-8")
            argv = sys.argv
            try:
                sys.argv = ["build_report.py", "--input", str(p), "--out", td]
                build_main()
            finally:
                sys.argv = argv
            text = (Path(td) / "summary.md").read_text(encoding="utf-8")
            self.assertIn("UNVERIFIED", text)
            self.assertIn("not like-for-like", text)
            self.assertNotIn("pr2_vs_v26.0", text.replace("不含 pr2_vs_v26.0 列", ""))
            self.assertIn("17.0", text)
            self.assertTrue((Path(td) / "compare.csv").exists())


if __name__ == "__main__":
    unittest.main()
