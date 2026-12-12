# G720 EVK PR2 Benchmark — 详细汇总报告

## 镜像与数据来源说明

| 数据来源 | 镜像 | 内核 | 说明 |
|---|---|---|---|
| **MTK 发布值** | `rity v26.0`（Yocto 26.0） | 6.6.137 | MTK AI Hub 公开 benchmark 数据，基于 **v26.0** 镜像 |
| **YIOU PR2** | `rity v26.1-pr2` | 6.6.152 | MobiWire/YIOU 团队在 **PR2** 镜像上的实测（`genio720-part1-benchmarks.md` PR2 列） |
| **本次实测** | `rity v26.1-pr2` | 6.6.152 | 本次在 PR2 镜像上的实测（性能模式，1 预热 + 3 正式轮均值/min-max） |

> **重要**：MTK 发布数据基于 **Yocto v26.0**（内核 6.6.137），而 PR2 是 **v26.1-pr2**（内核 6.6.152）。
> 本次实测与 YIOU PR2 同为 PR2 镜像，可直接比较；与 MTK 发布值的 `delta_pct` 包含镜像版本差异与复现差异，需结合 YIOU PR2 对照判断。
> VLM Prompt Mode 存在口径差异：gemma4-e2b/qwen3vl-2b 的 MTK 值含视觉步骤（incl. vision），qwen3.5-2b/4b 不含。

---

## 1. 跨模型对比总览

| 模型 | 类别 | Decode (tok/s) | delta_pct | Prompt Mode (tok/s) | 口径 | delta_pct | ViT (ms) | 答案一致 |
|---|---|---:|---:|---:|---:|---:|---:|:---:|
| gemma3-1b | llm | 25.77 | -2.55 | 569.89 | prefill | -2.25 | — | YES |
| gemma3-4b | llm | 5.78 | -2.49 | 171.82 | prefill | -2.81 | — | YES |
| gemma4-e2b | vlm | 11.30 | 5.95 | 130.88 | incl.vision | 2.25 | 1228.28 | YES |
| llama3.2-1b | llm | 26.00 | 4.35 | 389.48 | prefill | -2.77 | — | YES |
| llama3.2-3b | llm | 10.40 | 0.38 | 148.41 | prefill | -3.36 | — | YES |
| moonshine-tiny | asr | — | — | — | prefill | — | — | YES |
| qwen3-0.6b | llm | 21.73 | -5.25 | 505.83 | prefill | -5.62 | — | YES |
| qwen3-1.7b | llm | 13.80 | -0.27 | 258.31 | prefill | -1.68 | — | YES |
| qwen3-4b | llm | 7.20 | -0.64 | 122.53 | prefill | -2.43 | — | YES |
| qwen3-8b | llm | 4.80 | 0.92 | 78.30 | prefill | -2.33 | — | YES |
| qwen3-asr-0.6b | asr | 7.70 | 8.46 | 128.64 | prefill | 0.82 | — | YES |
| qwen3.5-2b | vlm | 9.27 | 0.09 | 252.43 | prefill | 0.65 | 611.11 | YES |
| qwen3.5-4b | vlm | 6.86 | -0.20 | 97.89 | prefill | 0.71 | 609.61 | YES |
| qwen3vl-2b | vlm | 14.69 | 1.81 | 203.97 | incl.vision | 2.11 | 496.25 | YES |
| whisper-base-8w16a | asr | 173.51 | -0.74 | — | prefill | — | — | YES |

---

## 2. 逐模型详细指标

## gemma3-1b

- 类别：llm  |  状态：runnable
- Runner：llm_cmdline_tool  |  max_tokens：250  |  preformatter：无
- Deviation：Gemma3 template + no --preformatter + tokenizer without 62 whitespace-only entries + -m 250
- 三轮答案一致：**YES**
- 已知问题：shipped script rejects GemmaNoInput and hangs on 62 whitespace-only tokenizer entries (n=1 per case); record is deviation run; not like-for-like

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 25.77 | 24.83–26.65 (3) | 25.47 | +1.16% | 26.44 | -2.55% |
| A3 Prompt Mode (tok/s) | 569.89 | 562.73–577.43 (3) | 553.74 | +2.92% | 583.01 | -2.25% |
| A5 TTFT runner (ms) | 231.72 | 231.32–231.93 (3) | — | — | — | — |
| A8 init (s) | 0.38 | 0.38–0.39 (3) | 0.36 | +5.47% | — | — |
| A8 swap (s) | 0.24 | 0.23–0.25 (3) | 0.23 | +3.04% | — | — |
| wall_sec (s) | 105.27 | 101.90–108.77 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode, MTK script as shipped: 26.00
- A1 Decode, deviation (record; not like-for-like): 25.47
- A1 Decode, deviation, prompt-level mean: 25.51
- A1 Decode, deviation, tool-page run: 25.88
- A2 Prefill, real tokens: 102.80
- A3 Prefill, MTK script as shipped: 26.00
- A3 Prefill, Prompt Mode, deviation (record; not like-for-like): 553.74
- A3 Prefill, Prompt Mode, deviation, tool-page run: 565.72
- A5 TTFT, runner-reported: 233.80
- A6 TTFT, wall-clock per prompt: 474.70
- A6 TTFT, from process start, warm: 1032.00
- A6 TTFT, from process start, cold (n = 1): 1724.00

---

## gemma3-4b

- 类别：llm  |  状态：runnable
- Runner：llm_cmdline_tool  |  max_tokens：250  |  preformatter：无
- Deviation：correct Yocto model-file names + Gemma3 template + no --preformatter + tokenizer without whitespace-only entries + -m 250
- 三轮答案一致：**YES**
- 已知问题：Yocto config DLA filenames do not match package (Overall_128t1024c_0.dla vs shipped); load fails at 0.1 s; record is deviation run; not like-for-like

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 5.78 | 5.74–5.81 (3) | 5.78 | +0.04% | 5.93 | -2.49% |
| A3 Prompt Mode (tok/s) | 171.82 | 170.69–172.50 (3) | 174.74 | -1.67% | 176.79 | -2.81% |
| A5 TTFT runner (ms) | 739.42 | 737.51–742.13 (3) | — | — | — | — |
| A8 init (s) | 1.02 | 1.00–1.04 (3) | 0.92 | +11.16% | — | — |
| A8 swap (s) | 1.74 | 1.70–1.77 (3) | 0.79 | +120.13% | — | — |
| wall_sec (s) | 474.76 | 472.55–478.07 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode, MTK script as shipped: 26.00
- A1 Decode, deviation (record; not like-for-like): 5.78
- A1 Decode, deviation, prompt-level mean: 5.79
- A1 Decode, deviation, tool-page run: 5.79
- A2 Prefill, real tokens: 32.50
- A3 Prefill, MTK script as shipped: 26.00
- A3 Prefill, Prompt Mode, deviation (record; not like-for-like): 174.74
- A3 Prefill, Prompt Mode, deviation, tool-page run: 176.46
- A5 TTFT, runner-reported: 735.10
- A6 TTFT, wall-clock per prompt: 1528.00
- A6 TTFT, from process start, warm: 2648.00
- A6 TTFT, from process start, cold (n = 1): 4457.00

---

## gemma4-e2b

- 类别：vlm  |  状态：runnable
- Runner：mllm_llava  |  max_tokens：512  |  preformatter：Gemma4NoInput
- MTK Prompt 口径：**incl_vision**
- 三轮答案一致：**YES**
- 已知问题：Prompt Mode includes vision step; definition mismatch

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 11.30 | 11.29–11.31 (3) | 10.89 | +3.81% | 10.67 | +5.95% |
| A3 Prompt Mode (tok/s) | 225.12 | 224.65–225.46 (3) | 221.16 | +1.79% | 128.00 | +75.88% |
| A3 incl. vision (tok/s) | 130.88 | 130.61–131.07 (3) | 128.16 | +2.12% | — | +2.25% |
| A4 ViT (ms) | 1228.28 | 1226.54–1230.69 (3) | 1259.90 | -2.51% | 1250.00 | -1.74% |
| A5 TTFT runner (ms) | 2934.76 | 2930.42–2940.80 (3) | — | — | — | — |
| A8 init (s) | 0.58 | 0.56–0.61 (3) | 0.57 | +2.33% | — | — |
| A8 swap (s) | 0.04 | 0.04–0.04 (3) | 0.03 | +13.51% | — | — |
| wall_sec (s) | 24.14 | 24.13–24.14 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 10.89
- A1 Decode, cold (n = 1): 10.76
- A2 Prefill, real tokens: 166.40
- A3 Prefill, Prompt Mode (record): 221.16
- A3 Prefill, incl. vision: 128.16
- A4 ViT / image encode: 1259.90
- A5 TTFT, runner-reported: 2997.10
- A6 TTFT, wall-clock per prompt: 3032.00
- A6 TTFT, from process start, warm: 3758.00
- A6 TTFT, from process start, cold (n = 1): 4261.00
- A8 Prefill→decode swap: 0.03

---

## llama3.2-1b

- 类别：llm  |  状态：runnable
- Runner：llm_cmdline_tool  |  max_tokens：512  |  preformatter：QwenNoInput
- Deviation：rerun with --preformatter Llama3NoInput
- 三轮答案一致：**YES**
- 已知问题：MTK script applies Qwen template to Llama model; literal run is the record; speed change <=1.3%

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 26.00 | 25.89–26.10 (3) | 25.62 | +1.50% | 24.92 | +4.35% |
| A3 Prompt Mode (tok/s) | 389.48 | 387.85–391.11 (3) | 383.21 | +1.64% | 400.57 | -2.77% |
| A5 TTFT runner (ms) | 344.59 | 344.06–345.11 (3) | — | — | — | — |
| A8 init (s) | 0.53 | 0.52–0.53 (3) | 0.53 | -0.30% | — | — |
| A8 swap (s) | 0.28 | 0.28–0.29 (3) | 0.29 | -2.00% | — | — |
| wall_sec (s) | 178.96 | 178.36–179.67 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 25.62
- A1 Decode, prompt-level mean: 25.69
- A1 Decode, Llama3NoInput deviation: 25.55
- A2 Prefill, real tokens: 166.40
- A3 Prefill, Prompt Mode (record): 383.21
- A3 Prefill, Prompt Mode, Llama3NoInput deviation: 380.29
- A5 TTFT, runner-reported: 336.30
- A6 TTFT, wall-clock per prompt: 624.80
- A6 TTFT, from process start, warm: 1336.00
- A6 TTFT, from process start, cold (n = 1): 2003.00
- A8 Prefill→decode swap: 0.29

---

## llama3.2-3b

- 类别：llm  |  状态：runnable
- Runner：llm_cmdline_tool  |  max_tokens：512  |  preformatter：QwenNoInput
- Deviation：rerun with --preformatter Llama3NoInput; Yocto YAML with stopToken [128001,128008,128009] enabled; rerun with both templates
- 三轮答案一致：**YES**
- 已知问题：MTK script applies Qwen template to Llama model; literal run is the record; shipped Yocto YAML stopToken is 128001 only; list [128001,128008,128009] is commented out

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 10.40 | 10.38–10.41 (3) | 10.45 | -0.49% | 10.36 | +0.38% |
| A3 Prompt Mode (tok/s) | 148.41 | 148.14–148.74 (3) | 147.93 | +0.32% | 153.56 | -3.36% |
| A5 TTFT runner (ms) | 875.48 | 874.45–877.39 (3) | — | — | — | — |
| A8 init (s) | 1.25 | 1.23–1.26 (3) | 1.24 | +0.75% | — | — |
| A8 swap (s) | 1.58 | 1.46–1.65 (3) | 0.75 | +111.51% | — | — |
| wall_sec (s) | 536.38 | 534.86–537.92 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 10.45
- A1 Decode, prompt-level mean: 10.45
- A1 Decode, Llama3NoInput deviation: 10.43
- A1 Decode, tool-page run: 10.44
- A1 Decode, tool-page, Llama3NoInput deviation: 10.36
- A2 Prefill, real tokens: 64.30
- A3 Prefill, Prompt Mode (record): 147.93
- A3 Prefill, Prompt Mode, Llama3NoInput deviation: 148.55
- A3 Prefill, Prompt Mode, tool-page run: 148.71
- A3 Prefill, Prompt Mode, tool-page, Llama3NoInput deviation: 148.25
- A5 TTFT, runner-reported: 867.50
- A6 TTFT, wall-clock per prompt: 1614.00

---

## moonshine-tiny

- 类别：asr  |  状态：runnable
- Runner：asr_cmdline_tool  |  max_tokens：—  |  preformatter：无
- 三轮答案一致：**YES**
- 已知问题：wall time only; memory sampling unreliable (run shorter than 0.25 s)

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| wall_sec (s) | 0.25 | 0.25–0.25 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- RTF, process-start-to-exit batch throughput proxy (not streaming latency), wall / input audio: 0.07

---

## qwen3-0.6b

- 类别：llm  |  状态：runnable
- Runner：llm_cmdline_tool  |  max_tokens：500  |  preformatter：Qwen3NoInput
- 三轮答案一致：**YES**
- 已知问题：A3 Prompt Mode -6.4% vs MTK, cause UNVERIFIED

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 21.73 | 20.30–22.49 (3) | 21.60 | +0.58% | 22.93 | -5.25% |
| A3 Prompt Mode (tok/s) | 505.83 | 499.46–509.49 (3) | 497.06 | +1.76% | 535.94 | -5.62% |
| A5 TTFT runner (ms) | 255.71 | 255.44–256.00 (3) | — | — | — | — |
| A8 init (s) | 0.26 | 0.25–0.27 (3) | 0.27 | -5.19% | — | — |
| A8 swap (s) | 0.15 | 0.14–0.17 (3) | 0.16 | -6.63% | — | — |
| wall_sec (s) | 218.23 | 208.25–237.46 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 21.60
- A1 Decode, prompt-level mean: 21.61
- A1 Decode, tool-page run: 22.04
- A2 Prefill, real tokens: 95.10
- A3 Prefill, Prompt Mode (record): 497.06
- A3 Prefill, Prompt Mode, tool-page run: 506.22
- A5 TTFT, runner-reported: 258.90
- A6 TTFT, wall-clock per prompt: 424.40
- A6 TTFT, from process start, warm: 881.00
- A6 TTFT, from process start, cold (n = 1): 1375.00
- A8 Prefill→decode swap: 0.16

---

## qwen3-1.7b

- 类别：llm  |  状态：runnable
- Runner：llm_cmdline_tool  |  max_tokens：384  |  preformatter：Qwen3NoInput
- 三轮答案一致：**YES**

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 13.80 | 13.76–13.84 (3) | 13.56 | +1.79% | 13.84 | -0.27% |
| A3 Prompt Mode (tok/s) | 258.31 | 258.08–258.65 (3) | 250.79 | +3.00% | 262.73 | -1.68% |
| A5 TTFT runner (ms) | 496.88 | 493.75–499.15 (3) | — | — | — | — |
| A8 init (s) | 0.55 | 0.54–0.56 (3) | 0.57 | -3.23% | — | — |
| A8 swap (s) | 0.38 | 0.37–0.38 (3) | 0.39 | -3.41% | — | — |
| wall_sec (s) | 291.85 | 291.09–292.79 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 13.56
- A1 Decode, prompt-level mean: 13.57
- A1 Decode, tool-page run: 13.30
- A2 Prefill, real tokens: 48.00
- A3 Prefill, Prompt Mode (record): 250.79
- A3 Prefill, Prompt Mode, tool-page run: 248.51
- A5 TTFT, runner-reported: 511.40
- A6 TTFT, wall-clock per prompt: 897.80
- A6 TTFT, from process start, warm: 1652.00
- A6 TTFT, from process start, cold (n = 1): 2732.00
- A8 Prefill→decode swap: 0.39

---

## qwen3-4b

- 类别：llm  |  状态：runnable
- Runner：llm_cmdline_tool  |  max_tokens：384  |  preformatter：Qwen3NoInput
- 三轮答案一致：**YES**
- 已知问题：shared weights; 2048c; tool-page prefill -6.4%

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 7.20 | 7.17–7.22 (3) | 7.08 | +1.75% | 7.25 | -0.64% |
| A3 Prompt Mode (tok/s) | 122.53 | 122.34–122.70 (3) | 120.86 | +1.38% | 125.58 | -2.43% |
| A5 TTFT runner (ms) | 1082.07 | 1079.13–1084.91 (3) | — | — | — | — |
| A8 init (s) | 0.91 | 0.87–0.99 (3) | 1.12 | -18.69% | — | — |
| A8 swap (s) | 0.04 | 0.04–0.04 (3) | 0.01 | +648.21% | — | — |
| wall_sec (s) | 532.76 | 531.23–534.82 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 7.08
- A1 Decode, prompt-level mean: 7.08
- A1 Decode, tool-page run: 7.09
- A2 Prefill, real tokens: 23.20
- A3 Prefill, Prompt Mode (record): 120.86
- A3 Prefill, Prompt Mode, tool-page run: 117.75
- A5 TTFT, runner-reported: 1060.00
- A6 TTFT, wall-clock per prompt: 1074.00
- A6 TTFT, from process start, warm: 2456.00
- A6 TTFT, from process start, cold (n = 1): 2870.00
- A8 Prefill→decode swap: 0.01

---

## qwen3-8b

- 类别：llm  |  状态：runnable
- Runner：llm_cmdline_tool  |  max_tokens：384  |  preformatter：Qwen3NoInput
- 三轮答案一致：**YES**
- 已知问题：INT16 act, INT8 KV; 2048c; 2 x 3.8 GB NPU files under 7.6 GB RAM

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 4.80 | 4.78–4.83 (3) | 4.72 | +1.78% | 4.76 | +0.92% |
| A3 Prompt Mode (tok/s) | 78.30 | 78.10–78.45 (3) | 76.41 | +2.47% | 80.17 | -2.33% |
| A5 TTFT runner (ms) | 1630.85 | 1622.44–1639.52 (3) | — | — | — | — |
| A8 init (s) | 3.16 | 3.11–3.19 (3) | — | — | — | — |
| A8 swap (s) | 3.09 | 3.06–3.15 (3) | 3.16 | -2.08% | — | — |
| wall_sec (s) | 878.50 | 876.37–881.15 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 4.72
- A1 Decode, prompt-level mean: 4.72
- A1 Decode, tool-page run: 4.77
- A2 Prefill, real tokens: 14.60
- A3 Prefill, Prompt Mode (record): 76.41
- A3 Prefill, Prompt Mode, tool-page run: 77.26
- A5 TTFT, runner-reported: 1677.00
- A6 TTFT, wall-clock per prompt: 4833.00
- A6 TTFT, from process start, after a previous run: 8347.00
- A6 TTFT, from process start, cold (n = 1): 8486.00
- A8 Prefill→decode swap: 3.16

---

## qwen3-asr-0.6b

- 类别：asr  |  状态：runnable
- Runner：asr_cmdline_tool  |  max_tokens：200  |  preformatter：无
- 三轮答案一致：**YES**
- 已知问题：decode +6.6% vs published, cause UNVERIFIED

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 7.70 | 7.70–7.71 (3) | 7.45 | +3.36% | 7.10 | +8.46% |
| A3 Prompt Mode (tok/s) | 128.64 | 128.56–128.78 (3) | 124.85 | +3.04% | 127.60 | +0.82% |
| A5 TTFT runner (ms) | 1145.85 | 1141.47–1151.88 (3) | — | — | — | — |
| wall_sec (s) | 5.74 | 5.69–5.78 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 7.45
- A1 Decode, cold (n = 1): 7.25
- A3 Prefill, Prompt Mode incl. audio encoder (record): 124.85
- A3 Prefill, Prompt Mode, cold (n = 1): 124.96
- A5 TTFT, runner-reported: 1160.90
- A6 TTFT, from process start, warm: 1743.00
- A6 TTFT, from process start, cold (n = 1): 2022.00
- A8 Prefill→decode swap: 0.03

---

## qwen3.5-2b

- 类别：vlm  |  状态：runnable
- Runner：mllm_llava  |  max_tokens：512  |  preformatter：Qwen3NoInputNoThink
- MTK Prompt 口径：**prefill_only**
- 三轮答案一致：**YES**
- 已知问题：Prompt Mode excludes vision step; definition mismatch

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 9.27 | 9.19–9.32 (3) | 9.17 | +1.07% | 9.26 | +0.09% |
| A3 Prompt Mode (tok/s) | 252.43 | 252.38–252.49 (3) | 250.63 | +0.72% | 250.80 | +0.65% |
| A3 incl. vision (tok/s) | 157.51 | 157.50–157.53 (3) | 156.90 | +0.39% | — | — |
| A4 ViT (ms) | 611.11 | 611.03–611.15 (3) | 610.30 | +0.13% | 610.00 | +0.18% |
| A5 TTFT runner (ms) | 1631.58 | 1630.58–1632.55 (3) | — | — | — | — |
| A8 init (s) | 0.79 | 0.76–0.84 (3) | 0.85 | -7.22% | — | — |
| A8 swap (s) | 0.05 | 0.05–0.05 (3) | 0.04 | +22.36% | — | — |
| wall_sec (s) | 36.13 | 36.00–36.38 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 9.17
- A1 Decode, cold (n = 1): 8.96
- A2 Prefill, real tokens: 157.60
- A3 Prefill, Prompt Mode (record): 250.63
- A3 Prefill, incl. vision: 156.90
- A4 ViT / image encode: 610.30
- A5 TTFT, runner-reported: 1636.40
- A6 TTFT, wall-clock per prompt: 1677.00
- A6 TTFT, from process start, warm: 2829.00
- A6 TTFT, from process start, cold (n = 1): 3681.00
- A8 Prefill→decode swap: 0.04

---

## qwen3.5-4b

- 类别：vlm  |  状态：runnable
- Runner：mllm_llava  |  max_tokens：512  |  preformatter：Qwen3NoInputNoThink
- MTK Prompt 口径：**prefill_only**
- 三轮答案一致：**YES**
- 已知问题：8 full + 24 linear attention; Prompt Mode excludes vision step; definition mismatch

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 6.86 | 6.79–6.89 (3) | 6.74 | +1.72% | 6.87 | -0.20% |
| A3 Prompt Mode (tok/s) | 97.89 | 97.67–98.01 (3) | 96.66 | +1.27% | 97.20 | +0.71% |
| A3 incl. vision (tok/s) | 79.38 | 79.25–79.45 (3) | 78.40 | +1.25% | — | — |
| A4 ViT (ms) | 609.61 | 609.09–610.58 (3) | 615.20 | -0.91% | 610.00 | -0.06% |
| A5 TTFT runner (ms) | 3230.65 | 3227.06–3236.72 (3) | — | — | — | — |
| A8 init (s) | 1.06 | 0.88–1.26 (3) | 1.01 | +5.00% | — | — |
| A8 swap (s) | 0.08 | 0.08–0.08 (3) | 0.07 | +10.35% | — | — |
| wall_sec (s) | 56.12 | 55.72–56.58 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 6.74
- A1 Decode, cold (n = 1): 6.72
- A2 Prefill, real tokens: 60.80
- A3 Prefill, Prompt Mode (record): 96.66
- A3 Prefill, incl. vision: 78.40
- A4 ViT / image encode: 615.20
- A5 TTFT, runner-reported: 3268.20
- A6 TTFT, wall-clock per prompt: 3343.00
- A6 TTFT, from process start, warm: 4660.00
- A6 TTFT, from process start, cold (n = 1): 5516.00
- A8 Prefill→decode swap: 0.07

---

## qwen3vl-2b

- 类别：vlm  |  状态：runnable
- Runner：mllm_llava  |  max_tokens：128  |  preformatter：Qwen3VLNoInput
- MTK Prompt 口径：**incl_vision**
- 三轮答案一致：**YES**
- 已知问题：ViT 503.4 vs 430 ms (+17%), cause UNVERIFIED; Prompt Mode definition inconsistent across VLMs; report incl. vision separately

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 14.69 | 14.69–14.70 (3) | 14.35 | +2.38% | 14.43 | +1.81% |
| A3 Prompt Mode (tok/s) | 337.37 | 335.03–341.67 (3) | 327.94 | +2.87% | 199.75 | +68.90% |
| A3 incl. vision (tok/s) | 203.97 | 202.93–205.78 (3) | 198.80 | +2.60% | — | +2.11% |
| A4 ViT (ms) | 496.25 | 494.79–497.42 (3) | 507.10 | -2.14% | 430.00 | +15.41% |
| A5 TTFT runner (ms) | 1260.19 | 1249.04–1267.22 (3) | — | — | — | — |
| A8 init (s) | 0.67 | 0.66–0.71 (3) | 0.73 | -7.58% | — | — |
| A8 swap (s) | 0.40 | 0.39–0.42 (3) | 0.54 | -25.15% | — | — |
| wall_sec (s) | 11.11 | 11.08–11.15 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- A1 Decode (record): 14.35
- A1 Decode, cold (n = 1): 13.88
- A2 Prefill, real tokens: 203.70
- A3 Prefill, Prompt Mode (record): 327.94
- A3 Prefill, incl. vision: 198.80
- A4 ViT / image encode: 507.10
- A5 TTFT, runner-reported: 1292.40
- A6 TTFT, wall-clock per prompt: 1828.00
- A6 TTFT, from process start, warm: 2742.00
- A6 TTFT, from process start, cold (n = 1): 3656.00
- A8 Prefill→decode swap: 0.54

---

## whisper-base-8w16a

- 类别：asr  |  状态：runnable
- Runner：asr_cmdline_tool  |  max_tokens：128  |  preformatter：无
- 三轮答案一致：**YES**
- 已知问题：PR2 encoder +8.0% vs v26.0 (not applicable in single-image report); MTK publishes no image/runner build; like-for-like UNVERIFIED

| 指标 | 本次实测 (mean) | min–max (n) | YIOU PR2 | 本次 vs YIOU | MTK 发布 | 本次 vs MTK |
|---|---:|---:|---:|---:|---:|---:|
| A1 Decode (tok/s) | 173.51 | 173.22–173.72 (3) | — | — | 174.80 | -0.74% |
| B1 encoder (ms) | 177.48 | 177.34–177.62 (3) | — | — | 160.60 | +10.51% |
| wall_sec (s) | 0.79 | 0.79–0.80 (3) | — | — | — | — |

**YIOU PR2 中记录但本次未解析的指标**（供参考）：

- Encoder (WAV loaded → encoder done): 174.50
- Decode: 169.00
- TTFT (encoder + forced prefix): 198.50

---

## 附录：Gemma3 / Llama3.2 四个模型的 Deviation 原因与解决方案

> 这四个模型的 MTK 随包脚本存在已知缺陷，无法直接产出可比数据。以下按 handoff 手册 1.5–1.8 记录原因、解决方案与可比性警告。

### gemma3-1b

**问题原因**：MTK 随包脚本指定 `--preformatter GemmaNoInput`，被 runner 拒绝为 `Invalid preformatter`；去掉 preformatter 后 tokenizer 在初始化阶段挂死（420s 超时）。根因是 `added_tokens.yaml` 中 62 条纯空白 token 条目（id 107 起，值为 `\n`、`\n\n` 等）。原脚本数据不可用（n=1 per case）。

**解决方案**：① 使用 Gemma3 对话模板格式化 10 个 prompt；② 移除 `--preformatter`（GemmaNoInput 无效）；③ 从 tokenizer `added_tokens.yaml` 删除 62 条纯空白条目（部署阶段自动完成，按原始文本行过滤，保留其余条目格式）；④ 保持 `-m 250`。修正后 4 轮全部成功，答案一致。

**可比性**：**not like-for-like**：tokenizer 改动会改变 token id、答案长度与耗时，故本次结果只作参考，不能与 MTK 发布值严格等价比较（本次 decode 25.77 vs MTK 26.44，−2.55%）。

**本次已执行的 deviation 运行**：

| 变体 | 退出码 | 墙钟时间 | 答案数 |
|---|---:|---:|---:|
| dev_gemma3_fix | 0 | 109.4s | 10 |

### gemma3-4b

**问题原因**：MTK Yocto 配置引用的 DLA 文件名缺少 `_hessian` 中缀（如 `..._Overall_128t1024c_0.dla`），而包内实际文件为 `..._Overall_hessian_128t1024c_0.dla`，导致加载阶段报 `Open file fail` / `Cannot load file`，0.1s 内失败。Android 配置的文件名是正确的。此外该包同样含 62 条纯空白 tokenizer 条目，修复文件名后会在 tokenizer 阶段挂死。模板与 tokenizer 阶段原脚本未到达，其行为未验证。

**解决方案**：① 修正 Yocto YAML 中 DLA 路径（在 `_Overall_` 后补 `_hessian`，匹配包内实际文件，部署阶段自动完成）；② 使用 Gemma3 对话模板；③ 移除 `--preformatter`；④ 删除 tokenizer 中 62 条纯空白条目；⑤ 保持 `-m 250`。修正后 4 轮全部成功，答案一致。

**可比性**：**not like-for-like**：tokenizer 与文件名修正改变了运行条件，与 MTK 发布值非严格等价（本次 decode 5.78 vs MTK 5.93，−2.49%）。

**本次已执行的 deviation 运行**：

| 变体 | 退出码 | 墙钟时间 | 答案数 |
|---|---:|---:|---:|
| dev_gemma3_fix | 0 | 477.2s | 10 |

### llama3.2-1b

**问题原因**：MTK 随包脚本使用 `--preformatter QwenNoInput`，即把 Qwen（ChatML）模板套用到 Llama 3.2 模型上。这是模板误用，影响 prompt 分词（真实 prompt tokens 46–58），但包内脚本如此设定，MTK 发布值也基于此模板，故 literal run 作为 record。

**解决方案**：① record 保持 MTK 原样（QwenNoInput）；② 另跑 `--preformatter Llama3NoInput` deviation，真实 prompt tokens 降至 15–28，速度变化 ≤1.3%，但答案不同。两者独立记录，不静默替换。

**可比性**：模板差异对速度影响小（≤1.3%），但答案不同；报告同时保留 record 与 deviation 结论。

**本次已执行的 deviation 运行**：

| 变体 | 退出码 | 墙钟时间 | 答案数 |
|---|---:|---:|---:|
| dev_llama3_template | 0 | 175.2s | 10 |

### llama3.2-3b

**问题原因**：两个问题：① 同 1B，MTK 脚本误用 Qwen（ChatML）模板；② Yocto YAML 的 `stopToken` 只设为 `128001`，MTK 原本注释掉的列表 `[128001, 128008, 128009]` 未启用，导致答案更容易触顶 （30/30 命中 512 token cap）。1B 包则带完整列表，疑似打包疏漏。

**解决方案**：① record 保持 MTK 原样（QwenNoInput + stopToken 128001）；② 另跑 `--preformatter Llama3NoInput` deviation；③ 补测启用 `stopToken: [128001, 128008, 128009]` 的变体（两种模板各跑一次），对比 cap 命中率、每答案耗时与 decode。

**可比性**：模板与 stop list 均影响答案长度与耗时；多项变体独立记录，不静默替换 record。

**本次已执行的 deviation 运行**：

| 变体 | 退出码 | 墙钟时间 | 答案数 |
|---|---:|---:|---:|
| dev_llama3_template | 0 | 534.3s | 10 |
| dev_stop_list | 0 | 536.2s | 10 |

---
