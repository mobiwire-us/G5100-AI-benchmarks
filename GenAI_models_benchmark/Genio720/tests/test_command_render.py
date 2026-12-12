"""Runner command rendering tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from command_builder import build_command, shell_line  # noqa: E402
from board_common import load_models  # noqa: E402


class TestCommandRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {m["id"]: m for m in load_models()["models"]}

    def test_llm(self):
        line = shell_line(self.models["qwen3-0.6b"])
        self.assertIn("llm_cmdline_tool", line)
        self.assertIn("--preformatter Qwen3NoInput", line)
        self.assertIn("-m 500", line)
        self.assertEqual(line.count(" -i "), 10)

    def test_vlm_image_runner(self):
        line = shell_line(self.models["qwen3vl-2b"])
        self.assertTrue(line.startswith("mllm_llava "))
        self.assertIn("-im /usr/share/llm/qwen3vl-2b/demo.jpeg", line)
        self.assertIn("--preformatter Qwen3VLNoInput", line)

    def test_vlm_package_runner(self):
        c = build_command(self.models["gemma4-e2b"])
        self.assertTrue(c["args"][0].endswith("/mllm_llava"))

    def test_asr_whisper(self):
        line = shell_line(self.models["whisper-base-8w16a"])
        self.assertIn("asr_cmdline_tool whisper", line)
        self.assertIn("--tokens 50258,50259,50359,50363", line)

    def test_asr_moonshine_prefix(self):
        c = build_command(self.models["moonshine-tiny"])
        self.assertTrue(c["shell_prefix"].startswith("MODELS="))
        self.assertNotIn("-m ", " ".join(c["args"]))

    def test_llama_deviation(self):
        line = shell_line(self.models["llama3.2-1b"], "llama3_template")
        self.assertIn("--preformatter Llama3NoInput", line)


if __name__ == "__main__":
    unittest.main()
