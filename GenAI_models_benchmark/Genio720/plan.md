# G720 EVK Benchmark 执行方案（PR2 单镜像）

> 来源：用户确认的 plan（`genio720-pr2-13model-benchmark`），并同步记录执行中发现的偏差。
> 依据：`G720-benchmark-handoff.md`、`genio720-part1-benchmarks.md`、4 篇 MTK LiteRT-GAI Yocto 官方文档。

## 用户需求

在 GENIO720 EVK（PR2 镜像，内核 6.6.152）上对本地 `models/` 目录中的模型包执行推理性能 benchmark。通过 SSH 访问 EVK，逐模型上传、部署并串行测试；每个模型 1 轮预热 + 3 轮正式测试，保留全部原始日志，校验输出一致性，并按 handoff 手册要求生成报告与对比文件。

## 范围与关键决策

- **目标共 15 个可运行模型**：8 LLM + 4 VLM + 3 ASR（依据 MTK G720 model-zoo 清单截图；用户确认全部测试，含 ASR 的 B1–B3 指标）。
- 本地已有 12 个包（7 LLM + 3 VLM + 3 ASR），状态 `runnable`。
- **下载中 3 个**：`qwen3-4b`（初始截断包已删除，重新下载）、`qwen3-8b`、`qwen3.5-4b`，状态 `pending_redownload`；到位并校验后恢复为 `runnable` 并纳入测试。
- `qwen3vl-4b`：MTK G720 model-zoo 该行为 "-"（无 G720 包，G5100 包在 G720 加载失败），唯一 skip 项，记入 `missing_assets.md`。
- 单镜像 PR2，不烧录、不做 v26.0 对比，报告省略 `pr2_vs_v26.0` 列，仅保留 vs MTK 发布值的 `delta_pct`。
- 每模型 `run0_warmup`（预热、不计均值）+ `run1`–`run3`（正式，mean + min–max）。
- 严格串行、cooldown（20s）、答案一致性校验、原始日志不可覆盖、离线重解析。
- **每个模型测试前执行官方 `set_performance.sh`**：CPU/GPU governor → performance、APU dvfs_debug 0、thermal disabled、cpuidle 关闭。重启后设置会丢失，故每次执行前重设；不重启 EVK，靠性能模式 + cooldown 保证跨模型一致性（与官方 Part 1 做法一致）。
- 凭据写入本地 `config/board.env`（已 gitignore）；SSH 连通性失败即停止，不猜测凭据。
- 包内 Windows `.bat` 仅作语义参考；实际命令按 MTK 文档 CLI 重建。

## 技术栈

- 主机端：Python 3.10+（环境实际 3.10），`paramiko`、`PyYAML`、`Jinja2`、`pandas`；测试用标准库 `unittest`（离线无法安装 pytest）。
- 远程：Paramiko SSH/SFTP；部署根目录 `/usr/share/llm/<MODEL_NAME>`。
- Runner：`llm_cmdline_tool`、`mllm_llava`（镜像或包内自带）、`asr_cmdline_tool`。
- 报告：Jinja2 生成 Markdown，pandas 生成 `compare.csv`。

## 实现方式

配置驱动 + 串行执行 + 原始日志不可变 + 离线解析。

关键做法：
- **逐模型精简上传**：按 Yocto YAML 引用与资产目录（DLA/tokenizer/encoder/prompts/images/wav）SFTP 上传，不做整包上传；模型间严格串行，模型内多文件并行（`--parallel N`，默认 4，每 worker 独立 SFTP 通道）以提高带宽利用率；支持 `--cleanup` 清理板卡副本或 `--keep-models` 保留。
- 预检门禁：SSH → `uname -r` 需为 `6.6.152` → 磁盘 → runner → `asr_cmdline_tool --list`。
- 命令渲染：LLM `llm_cmdline_tool YAML -i ... -m N`；VLM `mllm_llava YAML -i ... -im ... --preformatter ... -m N`；ASR `asr_cmdline_tool MODEL --wav ... -m N`（Moonshine 仅 `--wav`）。
- 每模型每轮独立目录，deviation 单独目录；答案 SHA256 一致性校验。
- 监控采样：LLM/VLM 约 0.88 Hz，ASR 4 Hz；采样失败标空，不臆测。
- 保留全部 deviation 与不可省略约束（Gemma3、Llama、VLM Prompt Mode、ASR、UNVERIFIED、not like-for-like、冷启动 n=1）。

## 目录结构

```text
config/
  board.env.example / board.env（本地凭据，gitignore）
  models.yaml / metrics.yaml / sources.yaml
scripts/
  bootstrap.sh / verify_assets.py / preflight_board.py
  deploy_board.py / command_builder.py / monitor_board.py
  run_benchmark.py / parse_results.py / build_report.py
  board_common.py
templates/
  monitor.sh.j2 / report.md.j2 / per_model.md.j2
tests/
  test_models_config.py / test_command_render.py / test_parser.py / test_report.py
data/raw/pr2/<model>/run0_warmup|run1|run2|run3/
reports/generated/
  summary.md / per_model/*.md / compare.csv / missing_assets.md / parsed.json
plan.md                 # 本文件
```

## 执行步骤（板卡就绪后）

```bash
# 0. 本地资产校验（无需板卡）
.venv/bin/python scripts/verify_assets.py

# 1. 板卡预检（SSH / 内核 / 磁盘 / runner）— 失败即停
.venv/bin/python scripts/preflight_board.py

# 2. 逐模型部署（--cleanup 用完清理；--keep-models 保留）
.venv/bin/python scripts/deploy_board.py --all --cleanup

# 3. dry-run 查看全部命令
.venv/bin/python scripts/run_benchmark.py --dry-run

# 4. 正式串行执行（断点续跑）
.venv/bin/python scripts/run_benchmark.py --resume

# 5. 离线解析与报告
.venv/bin/python scripts/parse_results.py
.venv/bin/python scripts/build_report.py
```

## 交付物

- `reports/generated/summary.md` — 中文总报告（PR2 + delta_pct vs MTK）
- `reports/generated/per_model/*.md` — 逐模型明细
- `reports/generated/compare.csv` — 跨模型对比（无 `pr2_vs_v26.0`）
- `reports/generated/missing_assets.md` — 缺包/损坏包/不可用指标
- `data/raw/pr2/<model>/run0_warmup|run1|run2|run3/` — 不可变原始日志（含 stdout/stderr/退出码/时间戳/答案哈希/监控采样）

## 验收清单

- [x] `models.yaml` 覆盖 15 个目标模型 + 1 skip：12 runnable + 3 pending_redownload + 1 skip（qwen3vl-4b）
- [x] 本地资产校验通过（12 包 OK；3 包 PENDING 下载中）
- [x] dry-run 通过（三类 runner 命令、预热+3轮、deviation）
- [x] 单元测试通过
- [x] 解析/报告链路用官方日志样例验证（delta_pct 与手册一致）
- [ ] 板卡预检通过（待 EVK 可达）
- [ ] 3 个下载中模型到位并校验为 runnable（qwen3-4b / qwen3-8b / qwen3.5-4b）
- [ ] 15 个模型 × 4 轮原始日志齐全（待执行）
- [ ] 报告生成并复核 UNVERIFIED / not like-for-like / 超差项（待执行）

## 当前状态

- 离线工程已完成，全部单元测试与 dry-run 通过。
- EVK 当前 SSH 不通；用户负责刷入 PR2 镜像并保障网络。
- `qwen3-4b`（截断包已删除）、`qwen3-8b`、`qwen3.5-4b` 三个包下载中；到位后需更新配置并纳入执行。
