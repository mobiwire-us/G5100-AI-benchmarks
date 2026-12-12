#!/usr/bin/env python3
"""Build a detailed report: our PR2 measurements vs YIOU PR2 vs MTK published."""
from __future__ import annotations

import json
from pathlib import Path

from board_common import ROOT, load_models

GENERATED = ROOT / "reports" / "generated"
OUT = GENERATED / "detailed_summary.md"


def fmt(v, digits: int = 2) -> str:
    if v is None or v == "":
        return "—"
    if isinstance(v, (int, float)):
        return f"{v:.{digits}f}"
    return str(v)


def pct(a: float | None, b: float | None) -> str:
    if a is None or b is None or b == 0:
        return "—"
    d = (a - b) / b * 100
    return f"{d:+.2f}%"


def get_metric(parsed: dict, part1: dict, model: dict) -> list[dict]:
    """Build per-metric comparison rows for one model."""
    m = parsed.get("metrics", {})
    pub = model.get("mtk_published") or {}
    p1 = part1
    basis = model.get("prompt_basis")

    rows = []

    def find_p1(candidates: list[str]) -> float | None:
        """Find YIOU PR2 value: exact label first, then first label containing all keywords."""
        for c in candidates:
            if c in p1:
                return p1[c]
        for label, val in p1.items():
            ll = label.lower()
            for c in candidates:
                keywords = [k.lower() for k in c.replace("(", " ").replace(")", " ").split() if len(k) > 2]
                if keywords and all(kw in ll for kw in keywords):
                    return val
        return None

    def add(label: str, key: str, p1_labels: list[str], pub_key: str | None = None, digits: int = 2) -> None:
        agg = m.get(key)
        if not agg:
            return
        ours = agg.get("mean")
        p1v = find_p1(p1_labels)
        pubv = pub.get(pub_key) if pub_key else None
        rows.append({
            "metric": label,
            "ours": fmt(ours, digits),
            "ours_minmax": f"{fmt(agg.get('min'), digits)}–{fmt(agg.get('max'), digits)}",
            "n": agg.get("n", 0),
            "part1": fmt(p1v, digits),
            "vs_part1": pct(ours, p1v),
            "mtk": fmt(pubv, digits),
            "vs_mtk": pct(ours, pubv) if agg.get("delta_pct") is None else f"{agg['delta_pct']:+.2f}%",
        })

    add("A1 Decode (tok/s)", "decode_tps", ["A1 Decode (record)"], "decode_tps")
    add("A3 Prompt Mode (tok/s)", "prompt_tps", ["A3 Prefill, Prompt Mode (record)"], "prompt_tps")
    add("A3 incl. vision (tok/s)", "prompt_incl_vision_tps", ["A3 Prefill, incl. vision"], None)
    add("A4 ViT (ms)", "vit_ms", ["A4 ViT / image encode"], "vit_ms")
    add("A5 TTFT runner (ms)", "ttft_runner_ms", [], None)
    add("A6 TTFT wall/prompt (ms)", "ttft_wall_ms", ["A6 TTFT, wall-clock per prompt"], None)
    add("A7 per answer (s)", "per_answer_s", ["A7-obs Observed time per answer, suite mean"], None)
    add("A8 init (s)", "init_s", ["A8 Init, warm"], None)
    add("A8 swap (s)", "swap_s", ["A8 Prefill→decode swap"], None)
    add("B1 encoder (ms)", "audio_encoder_ms", ["Encoder (after WAV loaded -> encoder done)", "B1 Audio encoder"], "encoder_ms")
    add("wall_sec (s)", "wall_sec", [], None)
    return rows


# gemma3 / llama3.2 四个模型的 deviation 原因与解决方案（来自 handoff 手册 1.5–1.8）
DEVIATION_DETAILS = {
    "gemma3-1b": {
        "reason": (
            "MTK 随包脚本指定 `--preformatter GemmaNoInput`，被 runner 拒绝为 `Invalid preformatter`；"
            "去掉 preformatter 后 tokenizer 在初始化阶段挂死（420s 超时）。根因是 `added_tokens.yaml` "
            "中 62 条纯空白 token 条目（id 107 起，值为 `\\n`、`\\n\\n` 等）。原脚本数据不可用（n=1 per case）。"
        ),
        "solution": (
            "① 使用 Gemma3 对话模板格式化 10 个 prompt；② 移除 `--preformatter`（GemmaNoInput 无效）；"
            "③ 从 tokenizer `added_tokens.yaml` 删除 62 条纯空白条目（部署阶段自动完成，按原始文本行过滤，"
            "保留其余条目格式）；④ 保持 `-m 250`。修正后 4 轮全部成功，答案一致。"
        ),
        "caveat": (
            "**not like-for-like**：tokenizer 改动会改变 token id、答案长度与耗时，故本次结果只作参考，"
            "不能与 MTK 发布值严格等价比较（本次 decode 25.77 vs MTK 26.44，−2.55%）。"
        ),
    },
    "gemma3-4b": {
        "reason": (
            "MTK Yocto 配置引用的 DLA 文件名缺少 `_hessian` 中缀（如 "
            "`..._Overall_128t1024c_0.dla`），而包内实际文件为 "
            "`..._Overall_hessian_128t1024c_0.dla`，导致加载阶段报 `Open file fail` / `Cannot load file`，"
            "0.1s 内失败。Android 配置的文件名是正确的。此外该包同样含 62 条纯空白 tokenizer 条目，"
            "修复文件名后会在 tokenizer 阶段挂死。模板与 tokenizer 阶段原脚本未到达，其行为未验证。"
        ),
        "solution": (
            "① 修正 Yocto YAML 中 DLA 路径（在 `_Overall_` 后补 `_hessian`，匹配包内实际文件，部署阶段自动完成）；"
            "② 使用 Gemma3 对话模板；③ 移除 `--preformatter`；④ 删除 tokenizer 中 62 条纯空白条目；"
            "⑤ 保持 `-m 250`。修正后 4 轮全部成功，答案一致。"
        ),
        "caveat": (
            "**not like-for-like**：tokenizer 与文件名修正改变了运行条件，与 MTK 发布值非严格等价"
            "（本次 decode 5.78 vs MTK 5.93，−2.49%）。"
        ),
    },
    "llama3.2-1b": {
        "reason": (
            "MTK 随包脚本使用 `--preformatter QwenNoInput`，即把 Qwen（ChatML）模板套用到 Llama 3.2 模型上。"
            "这是模板误用，影响 prompt 分词（真实 prompt tokens 46–58），但包内脚本如此设定，"
            "MTK 发布值也基于此模板，故 literal run 作为 record。"
        ),
        "solution": (
            "① record 保持 MTK 原样（QwenNoInput）；② 另跑 `--preformatter Llama3NoInput` deviation，"
            "真实 prompt tokens 降至 15–28，速度变化 ≤1.3%，但答案不同。两者独立记录，不静默替换。"
        ),
        "caveat": "模板差异对速度影响小（≤1.3%），但答案不同；报告同时保留 record 与 deviation 结论。",
    },
    "llama3.2-3b": {
        "reason": (
            "两个问题：① 同 1B，MTK 脚本误用 Qwen（ChatML）模板；② Yocto YAML 的 `stopToken` 只设为 "
            "`128001`，MTK 原本注释掉的列表 `[128001, 128008, 128009]` 未启用，导致答案更容易触顶 "
            "（30/30 命中 512 token cap）。1B 包则带完整列表，疑似打包疏漏。"
        ),
        "solution": (
            "① record 保持 MTK 原样（QwenNoInput + stopToken 128001）；② 另跑 `--preformatter Llama3NoInput` "
            "deviation；③ 补测启用 `stopToken: [128001, 128008, 128009]` 的变体（两种模板各跑一次），"
            "对比 cap 命中率、每答案耗时与 decode。"
        ),
        "caveat": "模板与 stop list 均影响答案长度与耗时；多项变体独立记录，不静默替换 record。",
    },
}


def cross_model_table(parsed: dict, models: dict) -> list[str]:
    """Build the cross-model summary table (same as summary.md)."""
    lines = [
        "## 1. 跨模型对比总览",
        "",
        "| 模型 | 类别 | Decode (tok/s) | delta_pct | Prompt Mode (tok/s) | 口径 | delta_pct | ViT (ms) | 答案一致 |",
        "|---|---|---:|---:|---:|---:|---:|---:|:---:|",
    ]
    for mid in sorted(parsed):
        entry = parsed[mid]
        model = models[mid]
        m = entry.get("metrics", {})
        dec = m.get("decode_tps", {})
        pr = m.get("prompt_tps", {})
        incl = m.get("prompt_incl_vision_tps", {})
        vit = m.get("vit_ms", {})
        if model.get("prompt_basis") == "incl_vision" and incl:
            shown, label = incl, "incl.vision"
        else:
            shown, label = pr, "prefill"
        lines.append(
            f"| {mid} | {model['category']} | {fmt(dec.get('mean'))} | {fmt(dec.get('delta_pct'))} "
            f"| {fmt(shown.get('mean'))} | {label} | {fmt(shown.get('delta_pct'))} "
            f"| {fmt(vit.get('mean'))} | {'YES' if entry.get('answer_consistent') else 'NO/UNKNOWN'} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    return lines


def deviation_section() -> list[str]:
    """Deviation reasons and solutions for gemma3 / llama3.2 four models."""
    lines = [
        "## 附录：Gemma3 / Llama3.2 四个模型的 Deviation 原因与解决方案",
        "",
        "> 这四个模型的 MTK 随包脚本存在已知缺陷，无法直接产出可比数据。以下按 handoff 手册 1.5–1.8 记录原因、解决方案与可比性警告。",
        "",
    ]
    raw_root = GENERATED.parent.parent / "data" / "raw" / "pr2"
    for mid in ("gemma3-1b", "gemma3-4b", "llama3.2-1b", "llama3.2-3b"):
        d = DEVIATION_DETAILS[mid]
        lines += [
            f"### {mid}",
            "",
            f"**问题原因**：{d['reason']}",
            "",
            f"**解决方案**：{d['solution']}",
            "",
            f"**可比性**：{d['caveat']}",
            "",
        ]
        # 实际执行的 deviation 运行结果
        dev_dirs = sorted((raw_root / mid).glob("dev_*")) if raw_root.exists() else []
        if dev_dirs:
            lines.append("**本次已执行的 deviation 运行**：")
            lines.append("")
            lines.append("| 变体 | 退出码 | 墙钟时间 | 答案数 |")
            lines.append("|---|---:|---:|---:|")
            for dd in dev_dirs:
                mp = dd / "meta.json"
                if mp.exists():
                    meta = json.loads(mp.read_text(encoding="utf-8"))
                    lines.append(
                        f"| {dd.name} | {meta.get('exit_code')} | {fmt(meta.get('wall_sec'), 1)}s "
                        f"| {len(meta.get('answers', []))} |"
                    )
            lines.append("")
    lines.append("---")
    lines.append("")
    return lines


def main() -> int:
    parsed = json.loads((GENERATED / "parsed.json").read_text(encoding="utf-8"))
    part1 = json.loads((GENERATED / "part1_pr2.json").read_text(encoding="utf-8"))
    cfg = load_models()
    models = {m["id"]: m for m in cfg["models"]}

    lines = [
        "# G720 EVK PR2 Benchmark — 详细汇总报告",
        "",
        "## 镜像与数据来源说明",
        "",
        "| 数据来源 | 镜像 | 内核 | 说明 |",
        "|---|---|---|---|",
        "| **MTK 发布值** | `rity v26.0`（Yocto 26.0） | 6.6.137 | MTK AI Hub 公开 benchmark 数据，基于 **v26.0** 镜像 |",
        "| **YIOU PR2** | `rity v26.1-pr2` | 6.6.152 | MobiWire/YIOU 团队在 **PR2** 镜像上的实测（`genio720-part1-benchmarks.md` PR2 列） |",
        "| **本次实测** | `rity v26.1-pr2` | 6.6.152 | 本次在 PR2 镜像上的实测（性能模式，1 预热 + 3 正式轮均值/min-max） |",
        "",
        "> **重要**：MTK 发布数据基于 **Yocto v26.0**（内核 6.6.137），而 PR2 是 **v26.1-pr2**（内核 6.6.152）。",
        "> 本次实测与 YIOU PR2 同为 PR2 镜像，可直接比较；与 MTK 发布值的 `delta_pct` 包含镜像版本差异与复现差异，需结合 YIOU PR2 对照判断。",
        "> VLM Prompt Mode 存在口径差异：gemma4-e2b/qwen3vl-2b 的 MTK 值含视觉步骤（incl. vision），qwen3.5-2b/4b 不含。",
        "",
        "---",
        "",
    ]
    lines += cross_model_table(parsed, models)
    lines.append("## 2. 逐模型详细指标")
    lines.append("")

    for mid in sorted(parsed.keys()):
        model = models[mid]
        p1 = part1.get(mid, {})
        rows = get_metric(parsed[mid], p1, model)
        lines.append(f"## {mid}")
        lines.append("")
        lines.append(f"- 类别：{model['category']}  |  状态：{model['status']}")
        lines.append(f"- Runner：{model['runner']}  |  max_tokens：{model.get('max_tokens', '—')}  |  preformatter：{model.get('preformatter') or '无'}")
        if model.get("prompt_basis"):
            lines.append(f"- MTK Prompt 口径：**{model['prompt_basis']}**")
        if model.get("deviations"):
            lines.append(f"- Deviation：{'; '.join(d['description'] for d in model['deviations'])}")
        lines.append(f"- 三轮答案一致：**{'YES' if parsed[mid].get('answer_consistent') else 'NO'}**")
        known = model.get("known_issues", [])
        if known:
            lines.append(f"- 已知问题：{'; '.join(known)}")
        lines.append("")
        lines.append("| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|")
        for r in rows:
            lines.append(f"| {r['metric']} | {r['ours']} | {r['ours_minmax']} ({r['n']}) | {r['part1']} | {r['vs_part1']} | {r['mtk']} | {r['vs_mtk']} |")
        lines.append("")
        # 补充 YIOU PR2 有但本次未解析的指标
        parsed_labels = {r["metric"] for r in rows}
        extra = [k for k in p1 if any(tok in k for tok in ("Decode", "Prefill", "TTFT", "ViT", "Encoder", "RTF", "WER"))]
        if extra:
            lines.append("**YIOU PR2 中记录但本次未解析的指标**（供参考）：")
            lines.append("")
            for k in extra[:12]:
                lines.append(f"- {k}: {fmt(p1[k])}")
            lines.append("")
        lines.append("---")
        lines.append("")

    lines += deviation_section()

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"detailed report -> {OUT} ({len(lines)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
