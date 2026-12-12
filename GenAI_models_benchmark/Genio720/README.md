# G720 EVK Benchmark (PR2, 15 target models)

Automated benchmark runner for MediaTek Genio 720 EVK, PR2 image only. Based on
`G720-benchmark-handoff.md`, `genio720-part1-benchmarks.md`, and the four MTK
LiteRT-GAI Yocto CLI documents.

## Scope

- 15 target runnable models per MTK G720 model-zoo: 8 LLM + 4 VLM + 3 ASR.
- 12 packages present locally (`runnable`); 3 downloading (`pending_redownload`):
  `qwen3-4b`, `qwen3-8b`, `qwen3.5-4b`.
- `qwen3vl-4b` is the only skip (no G720 package in MTK model-zoo).
- One warmup run + three measured runs per model, strictly serial.
- No image flashing, no v26.0 comparison, no `pr2_vs_v26.0` column.

## Setup

```bash
bash scripts/bootstrap.sh
.venv/bin/python -m pytest -q
cp config/board.env.example config/board.env   # fill credentials if needed
```

`config/board.env` is gitignored; never commit credentials.

## Workflow

```bash
# 0. Verify local packages (no board access)
.venv/bin/python scripts/verify_assets.py

# 1. Board preflight (SSH, kernel 6.6.152, disk, runners) — fails fast
.venv/bin/python scripts/preflight_board.py

# 2. Deploy one model at a time; --parallel sets SFTP channels within a model
.venv/bin/python scripts/deploy_board.py --model qwen3-0.6b
.venv/bin/python scripts/deploy_board.py --all --parallel 4 --cleanup

# 3. Run benchmark (dry-run first)
.venv/bin/python scripts/run_benchmark.py --dry-run
.venv/bin/python scripts/run_benchmark.py --resume

# 4. Parse offline and build reports (no board needed)
.venv/bin/python scripts/parse_results.py
.venv/bin/python scripts/build_report.py
```

## Deliverables

- `reports/generated/summary.md` — 中文总报告（PR2 + delta_pct vs MTK）
- `reports/generated/per_model/*.md` — 逐模型明细
- `reports/generated/compare.csv` — 跨模型对比（无 pr2_vs_v26.0）
- `reports/generated/missing_assets.md` — 缺包/损坏包/不可用指标
- `data/raw/pr2/<model>/run0_warmup|run1|run2|run3/` — 不可变原始日志

## Key constraints

- Serial execution only; cooldown between runs.
- Raw logs immutable; parsing changes require offline re-parse, not board re-run.
- All deviations, `[UNVERIFIED]`, `not like-for-like`, cold-start `n=1` preserved.
- Never auto-flash; never fabricate missing packages; never guess credentials.
