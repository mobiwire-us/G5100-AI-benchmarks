"""Parser tests with official-document stdout samples."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from parse_results import parse_text, delta_pct, aggregate  # noqa: E402

LLM_SAMPLE = """
Done model init. (Time taken: 0.531881s)
Num prompt tokens: 12
Done analyzing prompt in 0.505058s (253.436 tok/s)
Done model hot swapping. (Time taken: 0.38178s)
Response [Max Length = 500]:
Hello world.
[Latency]
      Prompt Mode: 253.436 tok/s
  Generative Mode: 11.6558 tok/s
"""

VLM_SAMPLE = """
INFO: Done LLaVA init. (Time taken: 1.32799s)
INFO: Done CLIP dla inference in: 0.420855s
INFO: Done analyzing prompt (Total 184 tokens) in 1.16786s (285.639 tok/s)
INFO: Done model hot swapping. (Time taken: 0.618979s)
Response [Max Length = 128]:
A bee.
[Latency]
      Prompt Mode: 285.639 tok/s
  Generative Mode: 9.38503 tok/s
"""

ASR_SAMPLE = """
INFO: Init done in 0.2982s
INFO: Audio encoder done in 0.404045s
INFO: Prompt tokens: 136
INFO: Prompt done: 136 tokens in 1.06607s (127.571 tok/s)
INFO: Hot swap done in 0.0244652s
Response [Max = 200]:
language English<asr_text>Everywhere that slave morality gains the ascendancy.
[Latency]
      Prompt Mode: 127.571 tok/s
  Generative Mode: 7.1084 tok/s
"""

MOONSHINE_SAMPLE = """
[INFO] Audio: 4.08713 s (65394 samples @ 16000 Hz)
============================================================
Transcription: It was the best of time. Once it was the worst of times.
============================================================
"""


class TestParser(unittest.TestCase):
    def test_llm_fields(self):
        p = parse_text(LLM_SAMPLE)
        self.assertAlmostEqual(p["decode_tps"], 11.6558, places=4)
        self.assertEqual(p["prompt_tps"], 253.436)
        self.assertIn("Hello world.", p["transcript"])

    def test_vlm_vit(self):
        p = parse_text(VLM_SAMPLE)
        self.assertAlmostEqual(p["vit_ms"], 420.855, places=2)  # 0.420855s -> ms
        self.assertEqual(p["decode_tps"], 9.38503)

    def test_asr_fields(self):
        p = parse_text(ASR_SAMPLE)
        self.assertAlmostEqual(p["audio_encoder_s"], 0.404045, places=6)
        self.assertEqual(p["decode_tps"], 7.1084)

    def test_moonshine_no_timing(self):
        p = parse_text(MOONSHINE_SAMPLE)
        self.assertNotIn("decode_tps", p)
        self.assertIn("best of time", p["transcript"])

    def test_aggregate_and_delta(self):
        agg = aggregate([1.0, 2.0, 3.0])
        self.assertEqual(agg, {"mean": 2.0, "min": 1.0, "max": 3.0, "n": 3})
        self.assertEqual(delta_pct(4.0, 5.0), -20.0)


if __name__ == "__main__":
    unittest.main()
