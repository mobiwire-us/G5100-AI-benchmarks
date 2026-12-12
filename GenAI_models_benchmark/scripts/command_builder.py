"""Render runner commands from models.yaml per MTK official CLI docs."""
from __future__ import annotations

from pathlib import Path

from board_common import deploy_name, load_board_env, load_models, runnable_models

ROOT = Path(__file__).resolve().parent.parent


def build_command(model: dict, variant: str = "record") -> dict:
    """Return {binary, args, shell_prefix, remote_dir}.

    variant: 'record' | deviation id (e.g. llama3_template, stop_list, gemma3_fix)
    """
    env = load_board_env()
    root = env.get("MODEL_ROOT", "/usr/share/llm")
    d = f"{root}/{deploy_name(model)}"
    cfg = model.get("config_yaml")
    cfg_path = f"{d}/{cfg}" if cfg else ""

    if model["category"] == "llm":
        pre = model.get("preformatter")
        if variant == "llama3_template":
            pre = "Llama3NoInput"
        if variant == "gemma3_fix" or model["id"] in {"gemma3-1b", "gemma3-4b"}:
            # 手册 deviation：Gemma3 不接受 --preformatter（GemmaNoInput 被拒为 Invalid）
            pre = None
        parts = [model["runner"], cfg_path]
        for p in model.get("prompts", []) or []:
            parts += ["-i", f"{d}/{p}"]
        if pre:
            parts += ["--preformatter", pre]
        parts += ["-m", str(model["max_tokens"])]
        return {"binary": model["runner"], "args": parts, "shell_prefix": "", "remote_dir": d}

    if model["category"] == "vlm":
        binary = model["runner"]
        if model.get("runner_source") == "package":
            binary = f"{d}/mllm_llava"
        parts = [binary, cfg_path]
        if model.get("prompts"):
            parts += ["-i", f"{d}/{model['prompts'][0]}"]
        if model.get("images"):
            parts += ["-im", f"{d}/{model['images'][0]}"]
        if model.get("preformatter"):
            parts += ["--preformatter", model["preformatter"]]
        parts += ["-m", str(model["max_tokens"])]
        return {"binary": binary, "args": parts, "shell_prefix": "", "remote_dir": d}

    if model["category"] == "asr":
        parts = [model["runner"], model["asr_model"]]
        if cfg_path:
            parts.append(cfg_path)
        parts += ["--wav", f"{d}/{model['wav']}"]
        if model.get("max_tokens"):
            parts += ["-m", str(model["max_tokens"])]
        if model.get("forced_tokens"):
            parts += ["--tokens", model["forced_tokens"]]
        prefix = f"MODELS={d} " if model["asr_model"] == "moonshine" else ""
        return {"binary": model["runner"], "args": parts, "shell_prefix": prefix, "remote_dir": d}

    raise ValueError(f"unknown category: {model['category']}")


def shell_line(model: dict, variant: str = "record") -> str:
    c = build_command(model, variant)
    return c["shell_prefix"] + " ".join(c["args"])


def plan_lines() -> list[str]:
    """One dry-run line per model/runtime variant."""
    cfg = load_models()
    lines = []
    for m in runnable_models(cfg):
        lines.append(f"{m['id']:24s} {m['category']:4s} {shell_line(m)}")
        for dev in m.get("deviations", []) or []:
            lines.append(f"{m['id'] + '/' + dev['id']:24s} {m['category']:4s} {shell_line(m, dev['id'])}")
    return lines
