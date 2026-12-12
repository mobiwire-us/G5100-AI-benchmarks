#!/usr/bin/env python3
"""Deploy one model at a time via SFTP: extract only YAML-referenced assets.

Default behavior removes the staged copy on the board after benchmarking data is
collected (call with --cleanup). Use --keep-models to retain deployed files.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from board_common import ROOT, connect, deploy_name, exec_cmd, load_board_env, load_models, runnable_models

MODELS_DIR = ROOT / "models"
STAGING_ROOT = ROOT / "data" / "staging"   # 工作区磁盘（/tmp 系统盘空间不足）


def yaml_referenced_paths(cfg_path: str) -> list[str]:
    """Extract /usr/share/llm/... paths from a Yocto YAML config."""
    return sorted(set(re.findall(r"/usr/share/llm/[^\s#\"']+", cfg_path)))


def stage_model(model: dict, staging: Path) -> tuple[Path, list[tuple[str, str]]]:
    """Extract required files; return (root, [(zip_rel, dest_rel)]).

    MTK package scripts push scripts/<yaml|prompts|images|wav> to the model root,
    and the runner CLI references them there. Lift those light inputs accordingly.
    """
    zpath = MODELS_DIR / model["package"]
    prefix_name = model.get("package_prefix") or model["id"]
    pairs: list[tuple[str, str]] = []

    with zipfile.ZipFile(zpath) as zf:
        names = zf.namelist()
        prefix = prefix_name + "/"
        # 1) All files under DLA/tokenizer/encoder/shared_weights dirs that YAML may reference
        for n in names:
            low = n.lower()
            if not n.startswith(prefix) or n.endswith("/"):
                continue
            if any(tag in low for tag in ("/tokenizer/", "/encoder/", "/1024c/", "/2048c/", "/256c/",
                                          "/llm_256t", "/llm_1t", "/shared_weights", "/dla/")):
                rel = n[len(prefix):]
                pairs.append((rel, rel))
        # 2) Scripts assets, lifted to model root
        def lift(base: str) -> None:
            zr = "scripts/" + base
            if prefix + zr in names:
                pairs.append((zr, base))
        for p in model.get("prompts", []) or []:
            lift(p)
        for p in model.get("images", []) or []:
            lift(p)
        if model.get("wav"):
            lift(model["wav"])
        if model.get("config_yaml"):
            lift(model["config_yaml"])
        if model.get("runner_source") == "package":
            pairs.append(("scripts/bin/mllm_llava", "mllm_llava"))

        pairs = sorted(set(pairs))
        for zip_rel, dest_rel in pairs:
            dest = staging / dest_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(prefix + zip_rel) as src, dest.open("wb") as out:
                while True:
                    chunk = src.read(1024 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
    return staging, pairs


def apply_gemma3_fixes(model: dict, staging: Path) -> dict:
    """Apply documented gemma3 deviations to the staged files.

    - gemma3-4b: YAML DLA names missing the `_hessian` infix -> fix to match package.
    - gemma3-1b: remove the 62 whitespace-only tokenizer entries that hang the tokenizer.
    Returns a summary dict; raises on unexpected layout.
    """
    report: dict[str, object] = {}
    if model["id"] not in {"gemma3-1b", "gemma3-4b"}:
        return report

    cfg = model.get("config_yaml")
    cfg_path = staging / cfg if cfg else None
    if cfg_path and cfg_path.exists():
        text = cfg_path.read_text(encoding="utf-8")
        if model["id"] == "gemma3-4b" and "_hessian" not in text:
            fixed = re.sub(r"_Overall_(\d+t\d+c)_0\.dla", r"_Overall_hessian_\1_0.dla", text)
            cfg_path.write_text(fixed, encoding="utf-8")
            report["yaml_fixed"] = fixed != text
        # gemma3-1b YAML is already correct; no change.

    if model["id"] in {"gemma3-1b", "gemma3-4b"}:
        tok = staging / "tokenizer" / "added_tokens.yaml"
        if tok.exists():
            import yaml as _yaml
            raw = tok.read_text(encoding="utf-8")
            data = _yaml.safe_load(raw)
            blank_ids = {str(k) for k, v in data.items() if isinstance(v, str) and v.strip() == ""}
            if blank_ids:
                # 按原始行结构删除“纯空白条目”的整块（含跨行引号字符串），
                # 保留其余条目的原始文本格式，避免 yaml-cpp 解析差异。
                out_lines: list[str] = []
                i = 0
                lines = raw.splitlines()
                while i < len(lines):
                    line = lines[i]
                    m = re.match(r"^(\d+):(.*)$", line)
                    if not m:
                        out_lines.append(line)
                        i += 1
                        continue
                    tid, rest = m.group(1), m.group(2)
                    if tid not in blank_ids:
                        out_lines.append(line)
                        i += 1
                        continue
                    # 跳过该条目，若是跨行引号值则一并跳过
                    i += 1
                    if rest.count("'") % 2 == 1:
                        while i < len(lines) and "'" not in lines[i]:
                            i += 1
                        if i < len(lines):
                            i += 1
                tok.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
                report["tokenizer_removed"] = len(blank_ids)
            else:
                report["tokenizer_removed"] = 0
    return report


def sftp_mkdirs(sftp, path: str) -> None:
    parts = [p for p in path.split("/") if p]
    cur = ""
    for p in parts:
        cur += "/" + p
        try:
            sftp.stat(cur)
        except FileNotFoundError:
            sftp.mkdir(cur)


def _upload_rels(client, staging: Path, remote_dir: str, rels: list[str]) -> tuple[int, int]:
    """Upload a slice of files on one dedicated SFTP channel.

    Returns (uploaded_bytes, skipped_count).
    """
    sftp = client.open_sftp()
    uploaded = 0
    skipped = 0
    try:
        for rel in rels:
            local = staging / rel
            dest = f"{remote_dir}/{rel}"
            size = local.stat().st_size
            try:
                remote_size = sftp.stat(dest).st_size
            except FileNotFoundError:
                remote_size = -1
            if remote_size == size:
                skipped += 1
                continue
            sftp.put(str(local), dest)
            uploaded += size
    finally:
        sftp.close()
    return uploaded, skipped


def deploy_one(client, model: dict, dry_run: bool = False, parallel: int = 1) -> dict:
    env = load_board_env()
    model_root = env.get("MODEL_ROOT", "/usr/share/llm")
    mid = model["id"]
    remote_dir = f"{model_root}/{deploy_name(model)}"
    result = {"id": mid, "remote_dir": remote_dir, "dry_run": dry_run, "parallel": parallel}

    STAGING_ROOT.mkdir(parents=True, exist_ok=True)
    if dry_run:
        with tempfile.TemporaryDirectory(dir=STAGING_ROOT) as td:
            _, pairs = stage_model(model, Path(td))
        result["files"] = len(pairs)
        result["lifted_inputs"] = [d for z, d in pairs if z != d]
        return result

    STAGING_ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGING_ROOT) as td:
        staging, pairs = stage_model(model, Path(td))
        result["deviations_applied"] = apply_gemma3_fixes(model, staging)
        dest_rels = [d for _, d in pairs]
        sftp = client.open_sftp()
        sftp_mkdirs(sftp, remote_dir)
        for rel in dest_rels:
            dest_dir = f"{remote_dir}/{rel}".rsplit("/", 1)[0]
            sftp_mkdirs(sftp, dest_dir)
        sftp.close()

        workers = max(1, min(parallel, len(dest_rels) or 1))
        slices = [dest_rels[i::workers] for i in range(workers)]
        uploaded = skipped = 0
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [
                pool.submit(_upload_rels, client, staging, remote_dir, part)
                for part in slices if part
            ]
            for f in futures:
                u, s = f.result()
                uploaded += u
                skipped += s

        if model.get("runner_source") == "package":
            exec_cmd(client, f"chmod +x {remote_dir}/mllm_llava")
        result["files"] = len(dest_rels)
        result["bytes_uploaded"] = uploaded
        result["files_skipped"] = skipped
    return result


def cleanup_one(client, model: dict) -> None:
    env = load_board_env()
    remote_dir = f"{env.get('MODEL_ROOT', '/usr/share/llm')}/{deploy_name(model)}"
    exec_cmd(client, f"rm -rf {remote_dir}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="model id; default all runnable models")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--cleanup", action="store_true", help="remove staged model from board after deploy")
    ap.add_argument("--keep-models", action="store_true", help="explicitly retain staged models")
    ap.add_argument("--parallel", type=int, default=4, help="parallel SFTP channels within one model (default 4)")
    args = ap.parse_args()
    cfg = load_models()
    models = runnable_models(cfg)
    if args.model:
        models = [m for m in models if m["id"] == args.model]
        if not models:
            print(f"unknown or unusable model: {args.model}")
            return 2

    if args.dry_run:
        for m in models:
            print(json.dumps(deploy_one(None, m, dry_run=True, parallel=args.parallel), ensure_ascii=False))
        return 0

    env = load_board_env()
    try:
        client = connect(env)
    except Exception as exc:
        print(f"deploy FAIL: SSH unreachable: {exc}")
        return 2

    results = []
    with client:
        for m in models:
            print(f"deploying {m['id']} (parallel={args.parallel}) ...", flush=True)
            res = deploy_one(client, m, parallel=args.parallel)
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))
            if args.cleanup and not args.keep_models:
                cleanup_one(client, m)
                print(f"cleaned {m['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
