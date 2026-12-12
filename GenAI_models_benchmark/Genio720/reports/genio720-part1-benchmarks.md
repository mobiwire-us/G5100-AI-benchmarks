# MTK G720 EVK benchmarking - Part 1. MediaTek-published model benchmarks

**Contents**

- [Summary](#summary)
- [1. Existing MediaTek models](#1-existing-mediatek-models):
  - [LLMs](#llms) ([1.1 Qwen3-0.6B](#11-qwen3-06b) · [1.2 Qwen3-1.7B](#12-qwen3-17b) · [1.3 Qwen3-4B](#13-qwen3-4b) · [1.4 Qwen3-8B](#14-qwen3-8b) · [1.5 gemma3-1B](#15-gemma3-1b-text-only) · [1.6 gemma3-4B](#16-gemma3-4b-text-only) · [1.7 llama3.2-1B](#17-llama32-1b-instruct) · [1.8 llama3.2-3B](#18-llama32-3b-instruct))
  - [VLMs](#vlms) ([1.9 Qwen3-VL-2B](#19-qwen3-vl-2b) · [1.10 Qwen3-VL-4B](#110-qwen3-vl-4b) · [1.11 Gemma4-E2B](#111-gemma4-e2b) · [1.12 Qwen3.5-2B](#112-qwen35-2b) · [1.13 Qwen3.5-4B](#113-qwen35-4b))
  - [ASR models](#asr-models) ([1.14 Whisper-base](#114-whisper-base-8w16a) · [1.15 Qwen3-ASR-0.6B](#115-qwen3-asr-06b) · [1.16 Moonshine-Tiny](#116-moonshine-tiny))

## Summary

- **This doc contains benchmarking results run by the MobiWire team on MediaTek's G720 EVK. It covers**:
  - 12 out of 13 LLM/VLM models from the [MediaTek AI Hub benchmark](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) (12 with [G720](https://genio.mediatek.com/doc/iot-aihub/ai_hub/model_zoo/litert_gai/litert_gai_g720.html) figures, 7 with [G5100](https://genio.mediatek.com/doc/iot-aihub/ai_hub/model_zoo/litert_gai/litert_gai_geniopro5100.html) figures)
  - 3 ASR models.
  - Ran on both V26.0 image and MediaTek's PR2 release rity v26.1-pr2 image. Answer consistency were checked on every test and are identical across the 3 runs and between v26.0 and PR2.

    | Setup | v26.0 run | PR2 run |
    | --- | --- | --- |
    | Image | rity v26.0 | rity v26.1-pr2 |
    | Kernel | 6.6.137 | 6.6.152 |
    | Neuron runtime and adapter | 8.2.16 | 8.2.16, md5-identical |
    | LLM runner (1.1–1.8) | llm\_cmdline\_tool from mtk-neuropilot-prebuilts 873f2dd | Same binary (md5-identical) |
    | VLM runner, Qwen3-VL-2B | mllm\_llava from prebuilts 873f2dd (the package ships no runner) | Same binary (md5-identical) |
    | VLM runner, Gemma4-E2B and Qwen3.5-2B/4B | The package's own mllm\_llava, byte-identical to the 873f2dd runner, with the 873f2dd runtime libraries | Same binary (md5-identical) |
    | ASR runner (1.14–1.16) | asr\_cmdline\_tool from prebuilts 873f2dd (whisper, qwen3-asr and moonshine modes) | Same binaries (md5-identical) |
    | Model packages | MediaTek AI Hub packages as shipped | Same files |
    | Commands | MediaTek's package scripts (Yocto branch); gemma3-1B and gemma3-4B use the deviation runs described in 1.5 and 1.6 | Same command files (byte-identical) |
- **LLM / VLM results:** V26.0 and PR2 base images produce very similar results; PR2 results are nearly all slightly slower than V26.0, mostly by 0.3–3 %; exceptions are listed per model.
  - 10 of 12 runnable LLM/VLM models reproduce MTK's "decode" results within ±5 % on MTK's own script**:** [Qwen3-0.6B](#11-qwen3-06b), [1.7B](#12-qwen3-17b), [4B](#13-qwen3-4b), [8B](#14-qwen3-8b), [Llama3.2-1B](#17-llama32-1b-instruct), [3B](#18-llama32-3b-instruct), [Qwen3-VL-2B](#19-qwen3-vl-2b), [Gemma4-E2B](#111-gemma4-e2b), [Qwen3.5-2B](#112-qwen35-2b), [4B](#113-qwen35-4b).
  - 2 of 12 runnable LLM/VLM models reproduce MTK's results within ±5 % after MobiWire applied some minor fixes: [Gemma3-1B](#15-gemma3-1b-text-only) and [4B](#16-gemma3-4b-text-only)
  - 3 metrics have gaps above ±5 %:
    - [Qwen3-VL-2B](#19-qwen3-vl-2b) image encoder performance: ViT 503.4 vs 430 ms (+17 %); cause \[UNVERIFIED\] ([see 1.9](#19-qwen3-vl-2b))
      - PR2 (v26.1-pr2, 2026-11-27): Qwen3-VL-2B ViT still +17.9 % vs MTK (507 vs 430 ms).
    - [Qwen3-0.6B](#11-qwen3-06b) Prompt Mode performance: 501.90 vs 535.94 tok/s (−6.4 %; tool-page −5.7 %); cause \[UNVERIFIED\] ([see 1.1](#11-qwen3-06b))
    - [Qwen3-4B](#13-qwen3-4b) tool-page prefill also −6.4 % (record −3.5 %, within ±5 %)
- **ASR results:** all 3 pass: [Qwen3-ASR-0.6B](#115-qwen3-asr-06b) decode 7.57 vs 7.1 tok/s with new MTK runner (Qwen3-ASR +6.6 % vs published, likely the newer runner \[UNVERIFIED\]); [Whisper-base](#114-whisper-base-8w16a) 3-run means within ±5 %.
  - PR2 (v26.1-pr2, 2026-11-27): Whisper-base encoder +8.0 % vs v26.0 (161.7 → 174.5 ms); Qwen3-ASR-0.6B within ±5 %.
- **Reportable to MediaTek: bugs and questions:**
  - [Gemma3-1B](#15-gemma3-1b-text-only) hangs on 62 whitespace-only tokenizer entries (n=1 per case) ([see 1.5](#15-gemma3-1b-text-only))
  - [Gemma3-4B](#16-gemma3-4b-text-only) fails at load (Yocto model-file names don't match the package) ([see 1.6](#16-gemma3-4b-text-only))
  - [Llama3.2-3B](#18-llama32-3b-instruct) stops only on token 128001; both Llama scripts use the Qwen template instead of Llama's template (speed change ≤1.3 %) ([see 1.8](#18-llama32-3b-instruct))
  - VLM "Prompt" definition inconsistent across models: [Qwen3-VL-2B](#19-qwen3-vl-2b) and [Gemma4-E2B](#111-gemma4-e2b) figures include the vision step, [Qwen3.5-2B](#112-qwen35-2b)/[4B](#113-qwen35-4b) do not (numeric matches)

* **Cross-vendor comparison:** every Qualcomm IQ9 (Genie) and NVIDIA-published Jetson decode figure here is above G720 (not like-for-like); should compare on G5100

## 1. Existing MediaTek models

### LLMs

#### 1.1 Qwen3-0.6B

**Setup**

- model: Qwen3-0.6B
- variant/precision: ctx 2,048; INT16 activations and KV; weight quant not stated
- runner: llm_cmdline_tool
- date: 2026-11-25
- setup: package qwen3-0.6b, llm\_cmdline\_tool; 2,048-token cache, 128-token chunk; INT16 activations and KV, weight quantisation not stated \[UNVERIFIED\]; `--preformatter Qwen3NoInput`, 10 sample prompts (14–27 tokens), `-m 500`. IQ9: [card](https://huggingface.co/qualcomm/Qwen3-0.6B) · Jetson: [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html).
- g5100_published: not listed
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- recreate_prefill_gap: run MTK's qwen3-0.6b package with its own script (llm\_cmdline\_tool, Qwen3NoInput, 10 sample prompts, `-m 500`); average the runner's per-run "Prompt Mode" summaries. Repeat with the [LLM tool page](https://genio.mediatek.com/doc/iot-aihub/ai_hub/supported_os/yocto/litert_gai/llm_cmdline_tool.html) command (intro prompt, `-m 512`).
- results_file: `team/results/qwen3-0.6b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 22.28 (21.95–22.48) | tok/s | 22.93 | −2.8 | 21.60 | −3.1 %; −5.8 % vs MTK |  |
| A1 Decode, prompt-level mean | 22.25 (20.95–22.61) | tok/s | 22.93 | −3.0 | 21.61 | −2.9 % |  |
| A1 Decode, tool-page run | 22.08 (21.83–22.46) | tok/s | 22.93 | −3.7 | 22.04 | −0.2 % |  |
| A2 Prefill, real tokens | 96.0 (55.2–106.9) | tok/s | not published |  | 95.1 | −1.0 % |  |
| A3 Prefill, Prompt Mode (record) | 501.90 (495.62–505.47) | tok/s | 535.94 | −6.4 | 497.06 | −1.0 %; −7.3 % vs MTK | The 10-prompt mix does not explain the gap (tool-page −5.7 %); cause \[UNVERIFIED\]. |
| A3 Prefill, Prompt Mode, prompt-level mean | 501.8 (481.7–506.9) | tok/s | 535.94 | −6.4 |  |  |  |
| A3 Prefill, Prompt Mode, tool-page run | 505.21 (504.67–505.65) | tok/s | 535.94 | −5.7: outside MTK's ±5 %, cause unknown \[UNVERIFIED\] | 506.22 | +0.2 % |  |
| A5 TTFT, runner-reported | 256.2 (253.1–267.1) | ms | not published |  | 258.9 | +1.0 % |  |
| A5-ref Jetson prefill, 2,048 tokens (not TTFT) | not measured: different prompt length | ms |  |  |  |  |  |
| A6 TTFT, wall-clock per prompt | 421.4 (396.7–446.7) | ms |  |  | 424.4 | +0.7 % |  |
| A6 TTFT, from process start, warm | 886 (883–893) | ms |  |  | 881 | −0.6 % |  |
| A6 TTFT, from process start, cold (n = 1) | 1,378 | ms |  |  | 1,375 | −0.2 % |  |
| A7-obs Observed time per answer, suite mean | 20.8 (5.25–24.0) | s |  |  | 21.5 | +3.3 % | 9 of 10 prompts appear to reach the `-m 500` cap \[UNVERIFIED inference\]. |
| A8 Init, warm | 0.28 | s |  |  | 0.27 | −3.6 % |  |
| A8 Init, cold (n = 1) | 0.53 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.16 (0.14–0.18) | s |  |  | 0.1645 | +0.2 % |  |
| A9 CPU avg (\~0.88 Hz) | 5.8 | % |  |  | 6.9 | +1.14 pp | Short frequency dips between samples cannot be excluded. |
| A9 CPU peak (\~0.88 Hz) | 12.1 | % |  |  | 13.2 | +1.14 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.02 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 91.5 (90.9–92.0) | % |  |  | 89.5 | −2.2 % |  |
| A12 MemAvailable drop | 717 (715–718) | MiB |  |  | 718 | +0.2 % |  |
| A12 Runner peak RSS | 383 (380–384) | MiB |  |  | 384 | +0.4 % |  |
| A13 Package size | 927.5 | MB |  |  | 927.5 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 37.2 | °C |  |  | 39.0 | +1.79 °C |  |
| A16 SoC temp max | 39.6 | °C |  |  | 41.9 |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| Qualcomm IQ9 | A1 Decode (record) | 88.2 | tok/s | [Qualcomm card](https://huggingface.co/qualcomm/Qwen3-0.6B) | Genie w4a16, ctx 4,096 vs MTK 2,048 |
| Jetson Orin Nano | A1 Decode (record) | 61.0 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson Orin Nano | A2 Prefill, real tokens | 4,601 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin Nano | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 445 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A1 Decode (record) | 98.9 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson Orin NX | A2 Prefill, real tokens | 7,619 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 269 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A1 Decode (record) | 162.5 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson AGX Orin | A2 Prefill, real tokens | 17,277 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 119 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A1 Decode (record) | 253.1 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson Thor | A2 Prefill, real tokens | 37,350 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 55 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |

#### 1.2 Qwen3-1.7B

**Setup**

- model: Qwen3-1.7B
- variant/precision: ctx 2,048; INT16 activations and KV; weight quant not stated
- runner: llm_cmdline_tool
- date: 2026-11-26
- setup: package qwen3-1.7b; llm\_cmdline\_tool; 2,048-token cache, 128-token chunk; INT16 activations and KV, weight quantisation not stated \[UNVERIFIED\]; Qwen3NoInput preformatter, 10 sample prompts, `-m 384`. IQ9: [card](https://huggingface.co/qualcomm/Qwen3-1.7B) · Jetson: [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html).
- g5100_published: not listed
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- results_file: `team/results/qwen3-1.7b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 13.69 (13.66–13.72) | tok/s | 13.84 | −1.1 | 13.56 | −1.0 %; −2.0 % vs MTK |  |
| A1 Decode, prompt-level mean | 13.70 (13.33–13.77) | tok/s | 13.84 | −1.0 | 13.57 | −0.9 % |  |
| A1 Decode, tool-page run | 13.71 (13.65–13.78) | tok/s | 13.84 | −0.9 | 13.30 | −2.9 % |  |
| A2 Prefill, real tokens | 49.1 (27.8–54.6) | tok/s | not published |  | 48.0 | −2.2 % |  |
| A3 Prefill, Prompt Mode (record) | 256.36 (255.29–256.94) | tok/s | 262.73 | −2.4 | 250.79 | −2.2 %; −4.5 % vs MTK |  |
| A3 Prefill, Prompt Mode, prompt-level mean | 256.34 (248.21–259.03) | tok/s | 262.73 | −2.4 |  |  |  |
| A3 Prefill, Prompt Mode, tool-page run | 254.96 | tok/s | 262.73 | −3.0 | 248.51 | −2.5 % |  |
| A5 TTFT, runner-reported | 500.3 (494.7–517.3) | ms | not published |  | 511.4 | +2.2 % |  |
| A5-ref Jetson prefill, 2,048 tokens (not TTFT) | not measured: different prompt length | ms |  |  |  |  |  |
| A6 TTFT, wall-clock per prompt | 884.0 (868.1–896.3) | ms |  |  | 897.8 | +1.6 % |  |
| A6 TTFT, from process start, warm | 1,644 (1,624–1,662) | ms |  |  | 1,652 | +0.5 % |  |
| A6 TTFT, from process start, cold (n = 1) | 2,636 | ms |  |  | 2,732 | +3.7 % |  |
| A7-obs Observed time per answer, suite mean | 28.9 (28.8–29.7) | s |  |  | 29.2 | +1.0 % | the flat \~29 s per prompt suggests every answer hit the 384-token cap \[UNVERIFIED inference\]. |
| A8 Init, warm | 0.57 | s |  |  | 0.57 | +0.0 % |  |
| A8 Init, cold (n = 1) | 1.06 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.38 (0.37–0.40) | s |  |  | 0.39 | +0.7 % |  |
| A9 CPU avg | 6.1 | % |  |  | 6.6 | +0.45 pp |  |
| A9 CPU peak | 14.6 | % |  |  | 15.1 | +0.50 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.02 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 93.1 (92.9–93.2) | % |  |  | 92.7 | −0.4 % |  |
| A12 MemAvailable drop | 1,673 (1,664–1,689) | MiB |  |  | 1,670 | −0.2 % |  |
| A12 Runner peak RSS | 942.7 (942.3–942.9) | MiB |  |  | 942.2 | −0.1 % |  |
| A13 Package size | 2,368.0 | MB |  |  | 2,368.0 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 38.3 | °C |  |  | 40.0 | +1.78 °C |  |
| A16 SoC temp max | 41.8 | °C |  |  | 43.5 |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| Qualcomm IQ9 | A1 Decode (record) | 37.2 | tok/s | [Qualcomm card](https://huggingface.co/qualcomm/Qwen3-1.7B) | Genie w4a16, ctx 4,096 vs MTK 2,048; prompt length unpublished; not like-for-like \[UNVERIFIED\] |
| Jetson Orin Nano | A1 Decode (record) | 32.3 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson Orin Nano | A2 Prefill, real tokens | 2,006 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin Nano | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 1,021 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A1 Decode (record) | 52.2 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson Orin NX | A2 Prefill, real tokens | 3,039 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 674 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A1 Decode (record) | 89.5 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson AGX Orin | A2 Prefill, real tokens | 6,644 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 308 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A1 Decode (record) | 135.1 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson Thor | A2 Prefill, real tokens | 14,082 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 145 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |

#### 1.3 Qwen3-4B

**Setup**

- model: Qwen3-4B
- variant/precision: ctx 2,048, shared weights; INT16 KV; weight quant not stated
- runner: llm_cmdline_tool
- date: 2026-11-26
- setup: package qwen3-4b; 2,048-token-cache build with shared weights (one weights file for both models); INT16 KV, weight quantisation not stated \[UNVERIFIED\]; llm\_cmdline\_tool, Qwen3NoInput preformatter, 10 sample prompts, `-m 384`. IQ9: [card](https://huggingface.co/qualcomm/Qwen3-4B) · Jetson: [AI Lab](https://www.jetson-ai-lab.com/models/qwen3-4b) · [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html).
- g5100_published: not listed
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- results_file: `team/results/qwen3-4b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 7.12 (7.10–7.14) | tok/s | 7.25 | −1.8 | 7.08 | −0.7 %; −2.4 % vs MTK |  |
| A1 Decode, prompt-level mean | 7.13 (6.97–7.18) | tok/s | 7.25 | −1.7 | 7.08 | −0.7 % |  |
| A1 Decode, tool-page run | 7.12 (7.08–7.14) | tok/s | 7.25 | −1.8 | 7.09 | −0.4 % |  |
| A2 Prefill, real tokens | 23.2 (12.8–25.7) | tok/s | not published |  | 23.2 | −0.3 % |  |
| A3 Prefill, Prompt Mode (record) | 121.16 (121.08–121.28) | tok/s | 125.58 | −3.5 | 120.86 | −0.3 %; −3.8 % vs MTK |  |
| A3 Prefill, Prompt Mode, prompt-level mean | 121.12 (117.04–121.81) | tok/s | 125.58 | −3.6 |  |  |  |
| A3 Prefill, Prompt Mode, tool-page run | 117.53 (117.12–118.34) | tok/s | 125.58 | −6.4: outside MTK's ±5 %, cause unknown \[UNVERIFIED\] | 117.75 | +0.2 % | The intro prompt is also the slowest of the 10 (p0 117.04–117.63). Qwen3-0.6B shows a similar intro-only gap (−5.7 %); common cause \[UNVERIFIED\]. |
| A5 TTFT, runner-reported | 1,058 (1,051–1,098) | ms | not published |  | 1,060 | +0.3 % |  |
| A5-ref Jetson prefill, 2,048 tokens (not TTFT) | not measured: different prompt length | ms |  |  |  |  |  |
| A6 TTFT, wall-clock per prompt | 1,069 (1,053–1,145) | ms |  |  | 1,074 | +0.5 % |  |
| A6 TTFT, from process start, warm | 2,268 (2,237–2,329) | ms |  |  | 2,456 | +8.3 %, outside ±5 % |  |
| A6 TTFT, from process start, cold (n = 1) | 2,836 | ms |  |  | 2,870 | +1.2 % |  |
| A7-obs Observed time per answer, suite mean | 53.7 (42.1–56.2) | s |  |  | 54.0 | +0.6 % | p1–p9 at \~55 s suggest the 384-token cap; the intro answer stops earlier \[UNVERIFIED inference\]. |
| A8 Init, warm | 0.94 | s |  |  | 1.12 | +19.1 %, outside ±5 % |  |
| A8 Init, cold (n = 1) | 1.50 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.0053 (0.0009–0.0466; shared weights) | s |  |  | 0.0056 | +6.9 %, outside ±5 % | Shared weights: swap \~5 ms, so wall-clock TTFT ≈ runner TTFT. |
| A9 CPU avg | 4.8 | % |  |  | 5.6 | +0.86 pp |  |
| A9 CPU peak | 20.0 | % |  |  | 18.4 | −1.61 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.01 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 96.5 (96.3–96.8) | % |  |  | 96.2 | −0.3 % |  |
| A12 MemAvailable drop | 3,040 (3,003–3,091) | MiB |  |  | 2,993 | −1.5 % |  |
| A12 Runner peak RSS | 1,956.9 (1,956.6–1,957.2) | MiB |  |  | 1,956.1 | −0.0 % |  |
| A13 Package size, files MTK's script loads | 2,811.5 | MB |  |  | 2,811.5 | +0.0 %; identical package files |  |
| A13 Package size, whole download | 12,956.6 | MB |  |  |  |  |  |
| A16 SoC temp avg | 38.9 | °C |  |  | 40.2 | +1.34 °C |  |
| A16 SoC temp max | 40.5 | °C |  |  | 43.7 |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| Qualcomm IQ9 | A1 Decode (record) | 17.7 | tok/s | [Qualcomm card](https://huggingface.co/qualcomm/Qwen3-4B) | Genie w4a16, ctx 4,096 vs MTK 2,048; short prompt, long response with thinking; prompt length unpublished; not like-for-like \[UNVERIFIED\] |
| Jetson Orin Nano | A1 Decode (record) | 12.4 | tok/s | [Jetson AI Lab](https://www.jetson-ai-lab.com/models/qwen3-4b) | Jetson AI Lab, llama.cpp, W4A16, 2K in / 128 out, 1 request; indicative |
| Jetson Orin NX | A1 Decode (record) | 29.2 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench, Qwen3-4B-Instruct-2507 |
| Jetson Orin NX | A2 Prefill, real tokens | 1,089 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 1,880.5 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A1 Decode (record) | 50.7 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench, Qwen3-4B-Instruct-2507 |
| Jetson AGX Orin | A2 Prefill, real tokens | 2,688 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 761.9 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A1 Decode (record) | 76.5 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench, Qwen3-4B-Instruct-2507: same size, newer checkpoint |
| Jetson Thor | A2 Prefill, real tokens | 5,617 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 364.6 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |

#### 1.4 Qwen3-8B

**Setup**

- model: Qwen3-8B
- variant/precision: ctx 2,048; INT16 activations, INT8 KV; weight quant not stated
- runner: llm_cmdline_tool
- date: 2026-11-26
- setup: package qwen3-8b (G720 and G5100 listed); llm\_cmdline\_tool; 2,048-token cache, 128-token chunk; INT16 activations, INT8 KV, weight quantisation not stated \[UNVERIFIED\]; Qwen3NoInput preformatter, 10 sample prompts, `-m 384`. IQ9: [card](https://huggingface.co/qualcomm/Qwen3-8B) · Jetson: [AI Lab](https://www.jetson-ai-lab.com/models/qwen3-8b) · [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html).
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- results_file: `team/results/qwen3-8b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 4.75 (4.74–4.76) | tok/s | 4.76 | −0.2 | 4.72 | −0.6 %; −0.8 % vs MTK | G5100 run: when we have a board. |
| A1 Decode, prompt-level mean | 4.75 (4.73–4.81) | tok/s | 4.76 | −0.2 | 4.72 | −0.6 % |  |
| A1 Decode, tool-page run | 4.77 (4.75–4.80) | tok/s | 4.76 | +0.2 | 4.77 | −0.0 % |  |
| A2 Prefill, real tokens | 14.8 (8.5–16.4) | tok/s | not published |  | 14.6 | −1.1 % |  |
| A3 Prefill, Prompt Mode (record) | 77.24 (77.05–77.40) | tok/s | 80.17 | −3.7 | 76.41 | −1.1 %; −4.7 % vs MTK |  |
| A3 Prefill, Prompt Mode, prompt-level mean | 77.23 (76.64–78.31) | tok/s | 80.17 | −3.7 |  |  |  |
| A3 Prefill, Prompt Mode, tool-page run | 78.29 | tok/s | 80.17 | −2.3 | 77.26 | −1.3 % |  |
| A5 TTFT, runner-reported | 1,659 (1,639–1,672) | ms | not published |  | 1,677 | +1.1 % |  |
| A5-ref Jetson prefill, 2,048 tokens (not TTFT) | not measured: different prompt length | ms |  |  |  |  |  |
| A6 TTFT, wall-clock per prompt | 4,851 (4,804–4,910) | ms |  |  | 4,833 | −0.4 % |  |
| A6 TTFT, from process start, after a previous run | 8,284 (8,087–8,472) | ms |  |  | 8,347 | +0.8 % |  |
| A6 TTFT, from process start, cold (n = 1) | 8,591 | ms |  |  | 8,486 | −1.2 % |  |
| A7-obs Observed time per answer, suite mean | 85.7 (84.7–86.0) | s |  |  | 86.2 | +0.5 % | the flat \~86 s per prompt suggests the cap \[UNVERIFIED inference\]. |
| A8 Init, after a previous run | 3.24 | s |  |  | 3.35 | +3.4 % |  |
| A8 Init, cold (n = 1) | 3.45 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 3.19 (3.13–3.27) | s |  |  | 3.1563 | −1.1 % | Two 3.8 GB NPU model files (7.6 GB) on 7,812 MiB of RAM; 3.19 s vs 0.16–0.78 s on smaller LLMs without shared weights. Likely cause: memory/page-cache pressure \[UNVERIFIED inference: no major-fault or swap-I/O data\]. |
| A9 CPU avg | 5.7 | % |  |  | 6.5 | +0.82 pp |  |
| A9 CPU peak | 27.4 | % |  |  | 24.4 | −2.99 pp | The 27.4 % peak is likely from memory/page-cache pressure \[UNVERIFIED inference\]. |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.02 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 90.7 (89.6–92.9) | % |  |  | 92.4 | +1.9 % |  |
| A12 MemAvailable drop | 4,281 (4,260–4,301) | MiB |  |  | 4,263 | −0.4 % |  |
| A12 Runner peak RSS | 3,323 (3,261–3,358) | MiB |  |  | 3,286 | −1.1 % |  |
| A13 Package size | 8,858.5 | MB |  |  | 8,858.5 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 40.0 | °C |  |  | 41.2 | +1.16 °C |  |
| A16 SoC temp max | 46.1 | °C |  |  | 48.1 |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| MTK G5100 (published) | A1 Decode (record) | 8.44 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A3 Prefill, Prompt Mode (record) | 536.44 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| Qualcomm IQ9 |  | no figure |  | [Qualcomm card](https://huggingface.co/qualcomm/Qwen3-8B) | Genie w4a16; card lists an IQ-9075 download but no rate |
| Jetson Orin Nano | A1 Decode (record) | 7.3 | tok/s | [Jetson AI Lab](https://www.jetson-ai-lab.com/models/qwen3-8b) | Jetson AI Lab, llama.cpp, W4A16, 2K in / 128 out, 1 request; indicative |
| Jetson Orin NX | A1 Decode (record) | 17.5 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson Orin NX | A2 Prefill, real tokens | 696 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 2,944 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A1 Decode (record) | 30.6 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson AGX Orin | A2 Prefill, real tokens | 1,480 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 1,384 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A1 Decode (record) | 46.4 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT llm\_bench |
| Jetson Thor | A2 Prefill, real tokens | 3,087 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 663 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |

#### 1.5 gemma3-1B (text only)

**Setup**

- model: gemma3-1B
- variant/precision: ctx 1,024; INT16 activations and KV; weight quant not stated
- runner: llm_cmdline_tool
- date: 2026-11-26
- deviation: record = deviation run (Gemma 3 template, no `--preformatter`, tokenizer without the 62 whitespace-only entries, `-m 250`); not like-for-like
- setup: package gemma3-1b; 1,024-token cache, 128-token chunk; INT16 activations and KV; weight quantisation not stated \[UNVERIFIED\]. MTK's script fails, so the record is the deviation described in 1.5 (Gemma 3 template, no `--preformatter`, tokenizer without the 62 whitespace-only entries, `-m 250`).
- g5100_published: not listed
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- note: MTK's script as shipped fails: `--preformatter GemmaNoInput` is rejected ("Invalid preformatter"), then the tokenizer hangs until our 300 s timeout; also with a valid preformatter and our image's runner.
- note: Hang trigger: the 62 whitespace-only tokenizer entries (tested configurations, n=1 per case); mechanism \[UNVERIFIED\].
- note: Deviation (tested working run): Gemma 3 template on MTK's 10 prompts, no `--preformatter`, tokenizer without the 62 entries, `-m 250`. In one-run-per-case tests, removing the 62 entries alone avoids the hang, and the template is needed only for a usable answer. The shipped preformatter is rejected as invalid, and dropping it alone does not avoid the hang. The working runs omit it; whether a valid replacement would also work is untested.
- recreate_hang: run the package script as shipped (hangs); remove the 62 whitespace-only tokenizer entries and rerun without the preformatter (runs); add the Gemma 3 template for a usable answer.
- results_file: `team/results/gemma3-1b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode, MTK script as shipped | not measured: run fails (invalid preformatter, tokenizer hang) | tok/s | 26.44 |  | not measured: run fails as on v26.0 |  | The run fails, so only the deviation run exists. Next: report the tokenizer bug to MediaTek. |
| A1 Decode, deviation (record; not like-for-like) | 26.88 (26.68–27.11) | tok/s | 26.44 | +1.7 | 25.47 | −5.3 %, outside ±5 %; −3.7 % vs MTK | Never like-for-like: the tokenizer change can affect token ids, answer length and timing \[UNVERIFIED\]. No IQ9 figure (Qualcomm's [Hugging Face models](https://huggingface.co/qualcomm) list no Gemma 3 1B card). No NVIDIA-published figure in [Jetson AI Lab](https://www.jetson-ai-lab.com/models/gemma3-1b) or the TRT table. Orin Nano 8 GB, independent, non-comparable (Ollama, Q4\_K\_M GGUF, JetPack 6, 15 W, aggregate over concurrent users): [11.8 tok/s at 1 user, 88.1 tok/s at 16 users](https://www.navyaai.com/blog/jetson-orin-nano-llm-benchmark) (as posted; not NVIDIA-published). |
| A1 Decode, deviation, prompt-level mean | 26.86 (24.36–27.12) | tok/s | 26.44 | +1.6 | 25.51 | −5.0 %, outside ±5 % |  |
| A1 Decode, deviation, tool-page run | 27.10 | tok/s | 26.44 | +2.5 | 25.88 | −4.5 % |  |
| A2 Prefill, real tokens | 105.7 (62.3–116.1) | tok/s | not published |  | 102.8 | −2.7 % |  |
| A3 Prefill, MTK script as shipped | not measured: run fails (invalid preformatter, tokenizer hang) | tok/s | 583.01 |  | not measured: run fails as on v26.0 |  |  |
| A3 Prefill, Prompt Mode, deviation (record; not like-for-like) | 568.58 (566.18–570.22) | tok/s | 583.01 | −2.5 | 553.74 | −2.6 %; −5.0 % vs MTK |  |
| A3 Prefill, Prompt Mode, deviation, prompt-level mean | 568.62 (548.83–576.35) | tok/s | 583.01 | −2.5 |  |  |  |
| A3 Prefill, Prompt Mode, deviation, tool-page run | 570.23 | tok/s | 583.01 | −2.2 | 565.72 | −0.8 % |  |
| A5 TTFT, runner-reported | 227.2 (222.7–239.4) | ms | not published |  | 233.8 | +2.9 % |  |
| A6 TTFT, wall-clock per prompt | 463.7 (426.3–482.5) | ms |  |  | 474.7 | +2.4 % |  |
| A6 TTFT, from process start, warm | 1,017 (1,009–1,031) | ms |  |  | 1,032 | +1.5 % |  |
| A6 TTFT, from process start, cold (n = 1) | 1,731 | ms |  |  | 1,724 | −0.4 % |  |
| A7-obs Observed time per answer, suite mean | 9.55 (7.67–10.74) | s |  |  | 10.10 | +5.8 %, outside ±5 % |  |
| A8 Init, warm | 0.36 | s |  |  | 0.36 | +0.0 % |  |
| A8 Init, cold (n = 1) | 0.76 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.23 (0.22–0.25) | s |  |  | 0.23 | +2.6 % |  |
| A9 CPU avg | 6.7 | % |  |  | 7.5 | +0.73 pp |  |
| A9 CPU peak | 11.5 | % |  |  | 14.8 | +3.30 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.01 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 87.9 (85.2–91.9) | % |  |  | 81.8 | −6.9 %, outside ±5 % |  |
| A12 MemAvailable drop | 894 (892–898) | MiB |  |  | 904 | +1.1 % |  |
| A12 Runner peak RSS | 594.4 (594.0–594.8) | MiB |  |  | 591.9 | −0.4 % |  |
| A13 Package size | 1,627.9 | MB |  |  | 1,627.9 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 38.7 | °C |  |  | 39.5 | +0.76 °C |  |
| A16 SoC temp max | 42.4 | °C |  |  | 43.2 |  |  |
| A17 Output text artefact of the deviation | some spacing prints as "▁▁" (SentencePiece space mark) |  |  |  | unchanged: md5 identical to v26.0 |  |  |

#### 1.6 gemma3-4B (text only)

**Setup**

- model: gemma3-4B
- variant/precision: ctx 1,024; INT16 activations and KV; weight quant not stated
- runner: llm_cmdline_tool
- date: 2026-11-26
- deviation: record = four-change deviation run (see the notes below); not like-for-like
- setup: package gemma3-4b; 1,024-token cache, 128-token chunk; INT16 activations and KV; weight quantisation not stated \[UNVERIFIED\]. Record = the four-change deviation described in 1.6, `-m 250`.
- g5100_published: not listed
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- note: MTK's script as shipped fails at model load (0.1 s): the Yocto config's model-file names don't match the package; the Android config matches.
- note: Template and tokenizer stages not reached; the gemma3-1B issues are expected but untested on 4B \[UNVERIFIED\].
- note: Deviation, four changes: (1) Yocto model-file references corrected; (2) Gemma 3 template; (3) no `--preformatter`; (4) tokenizer without whitespace-only entries; 10 prompts, `-m 250`. Whether changes 2–4 are needed on 4B: \[UNVERIFIED\].
- recreate_load_failure: run the package's Yocto command (fails); compare the model-file names in the Yocto config with the files in the package and with the Android config.
- results_file: `team/results/gemma3-4b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode, MTK script as shipped | not measured: run fails at model load | tok/s | 5.93 |  | not measured: run fails as on v26.0 |  | The run fails at model load, so only the deviation run exists. Next: add the config mismatch to the MediaTek bug report. |
| A1 Decode, deviation (record; not like-for-like) | 5.87 (5.86–5.88) | tok/s | 5.93 | −1.0 | 5.78 | −1.5 %; −2.5 % vs MTK | Never like-for-like: the tokenizer change can affect token ids, answer length and timing \[UNVERIFIED\]. No IQ9 figure (Qualcomm's [Hugging Face models](https://huggingface.co/qualcomm) list no Gemma 3 4B card). No NVIDIA-published figure in [Jetson AI Lab](https://www.jetson-ai-lab.com/models/gemma3-4b) or the TRT table. Orin Nano 8 GB, independent, non-comparable (Ollama, Q4\_K\_M GGUF, JetPack 6, 15 W, single user, serialized): [\~9.5 tok/s](https://www.navyaai.com/blog/jetson-orin-nano-llm-benchmark) (as posted; not NVIDIA-published); indicative. |
| A1 Decode, deviation, prompt-level mean | 5.87 (5.81–5.89) | tok/s | 5.93 | −1.0 | 5.79 | −1.4 % |  |
| A1 Decode, deviation, tool-page run | 5.84 (5.79–5.87) | tok/s | 5.93 | −1.5 | 5.79 | −0.8 % |  |
| A2 Prefill, real tokens | 32.7 (19.4–36.1) | tok/s | not published |  | 32.5 | −0.6 % |  |
| A3 Prefill, MTK script as shipped | not measured: run fails at model load | tok/s | 176.79 |  | not measured: run fails as on v26.0 |  |  |
| A3 Prefill, Prompt Mode, deviation (record; not like-for-like) | 175.76 (175.38–176.51) | tok/s | 176.79 | −0.6 | 174.74 | −0.6 %; −1.2 % vs MTK |  |
| A3 Prefill, Prompt Mode, deviation, prompt-level mean | 175.69 (171.32–177.87) | tok/s | 176.79 | −0.6 |  |  |  |
| A3 Prefill, Prompt Mode, deviation, tool-page run | 177.70 | tok/s | 176.79 | +0.5 | 176.46 | −0.7 % |  |
| A5 TTFT, runner-reported | 730.6 (720.3–748.8) | ms | not published |  | 735.1 | +0.6 % |  |
| A6 TTFT, wall-clock per prompt | 1,506 (1,484–1,545) | ms |  |  | 1,528 | +1.4 % |  |
| A6 TTFT, from process start, warm | 2,612 (2,601–2,630) | ms |  |  | 2,648 | +1.4 % |  |
| A6 TTFT, from process start, cold (n = 1) | 4,392 | ms |  |  | 4,457 | +1.5 % | Major page faults: 102 per run (55–185) warm vs 783 cold. |
| A7-obs Observed time per answer, suite mean | 44.1 (43.9–44.6) | s |  |  | 44.8 | +1.6 % | the flat \~44 s per prompt suggests the cap \[UNVERIFIED inference\]. |
| A8 Init, warm | 0.90 | s |  |  | 0.92 | +2.2 % |  |
| A8 Init, cold (n = 1) | 1.81 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.78 (0.76–0.81) | s |  |  | 0.79 | +2.2 % |  |
| A9 CPU avg | 5.0 | % |  |  | 5.9 | +0.88 pp |  |
| A9 CPU peak | 14.4 | % |  |  | 19.2 | +4.85 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.01 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 95.5 (93.7–98.8) | % |  |  | 92.6 | −3.0 % |  |
| A12 MemAvailable drop | 2,502 (2,484–2,523) | MiB |  |  | 2,489 | −0.5 % |  |
| A12 Runner peak RSS | 1,965.9 (1,960.6–1,969.1) | MiB |  |  | 1,965.9 | +0.0 % |  |
| A13 Package size | 5,272.2 | MB |  |  | 5,272.2 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 39.4 | °C |  |  | 40.3 | +0.85 °C |  |
| A16 SoC temp max | 45.3 | °C |  |  | 45.5 |  |  |
| A17 Output text artefacts of the deviation | stray "▁▁" marks and some garbled words (e.g. "onenormous") |  |  |  | unchanged: md5 identical to v26.0 |  | Cause of the artefacts and any effect on speed \[UNVERIFIED\]. |

#### 1.7 llama3.2-1B-Instruct

**Setup**

- model: llama3.2-1B-Instruct
- variant/precision: ctx 1,024; symmetric W4, A16, INT16 KV
- runner: llm_cmdline_tool
- date: 2026-11-25
- setup: package llama3.2-1b; 1,024-token cache, 128-token chunk; symmetric 4-bit weights, 16-bit activations, INT16 KV; `--preformatter QwenNoInput` (MTK's choice), 10 sample prompts, `-m 512`; Llama3NoInput deviation run; tool-page runs with both templates (not in the table). IQ9: [card](https://huggingface.co/qualcomm/Llama-v3.2-1B-Instruct).
- g5100_published: not listed
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- recreate_template: run MTK's script as shipped, then again with `--preformatter Llama3NoInput`; compare speed and answers.
- results_file: `team/results/llama3.2-1b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 25.69 (25.05–26.06) | tok/s | 24.92 | +3.1 | 25.62 | −0.3 %; +2.8 % vs MTK | MTK's script applies a Qwen (ChatML) template to a Llama 3 model; the literal run is the record. Jetson: no NVIDIA-published 1B result in the TRT table or the [Jetson AI Lab catalog](https://www.jetson-ai-lab.com/models/); Orin Nano 8 GB, community-reported, non-comparable (MLC q4f16, 18 in / 128 out): [86.47 tok/s decode](https://forums.developer.nvidia.com/t/orin-nano-benchmark-on-r36-4-3-jetpack6-2/321250/6) (as posted; not NVIDIA-published). |
| A1 Decode, prompt-level mean | 25.71 (24.52–26.08) | tok/s | 24.92 | +3.2 | 25.69 | −0.1 % |  |
| A1 Decode, Llama3NoInput deviation | 26.01 (25.93–26.09) | tok/s | 24.92 | +4.4 | 25.55 | −1.8 % | Real prompt tokens 46–58 → 15–28 (A2 78.8 tok/s); decode and prefill change ≤1.3 %; answers differ. |
| A2 Prefill, real tokens | 170.2 (140.4–179.7) | tok/s | not published |  | 166.4 | −2.2 % |  |
| A3 Prefill, Prompt Mode (record) | 391.75 (384.88–396.15) | tok/s | 400.57 | −2.2 | 383.21 | −2.2 %; −4.3 % vs MTK |  |
| A3 Prefill, Prompt Mode, prompt-level mean | 392.0 (376.8–398.2) | tok/s | 400.57 | −2.1 |  |  |  |
| A3 Prefill, Prompt Mode, Llama3NoInput deviation | 395.44 (394.63–395.85) | tok/s | 400.57 | −1.3 | 380.29 | −3.8 % |  |
| A5 TTFT, runner-reported | 329.1 (321.9–345.0) | ms | not published |  | 336.3 | +2.2 % |  |
| A6 TTFT, wall-clock per prompt | 614.2 (599.2–641.8) | ms |  |  | 624.8 | +1.7 %; vs v26.0 re-parse 614.1 |  |
| A6 TTFT, from process start, warm | 1,316 (1,310–1,325) | ms |  |  | 1,336 | +1.5 % |  |
| A6 TTFT, from process start, cold (n = 1) | 2,064 | ms |  |  | 2,003 | −2.9 % |  |
| A7-obs Observed time per answer, suite mean (15/30 end on a stop token, 15/30 hit the 512 cap) | 17.7 (8.5–21.5) | s |  |  | 17.8 | +0.4 % |  |
| A8 Init, warm | 0.51 | s |  |  | 0.53 | +3.9 % |  |
| A8 Init, cold (n = 1) | 0.93 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.29 (0.27–0.30) | s |  |  | 0.29 | +1.2 % |  |
| A9 CPU avg | 6.2 | % |  |  | 6.8 | +0.58 pp |  |
| A9 CPU peak | 12.2 | % |  |  | 13.4 | +1.25 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.02 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 90.3 (87.9–91.6) | % |  |  | 90.2 | −0.1 % |  |
| A12 MemAvailable drop | 1,297 (1,292–1,302) | MiB |  |  | 1,293 | −0.3 % |  |
| A12 Runner peak RSS | 711.6 (711.5–711.7) | MiB |  |  | 712.6 | +0.1 % |  |
| A13 Package size | 1,778.7 | MB |  |  | 1,778.7 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 38.1 | °C |  |  | 40.1 | +2.01 °C |  |
| A16 SoC temp max | 41.7 | °C |  |  | 43.5 |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| Qualcomm IQ9 | A1 Decode (record) | 41.6 | tok/s | [Qualcomm card](https://huggingface.co/qualcomm/Llama-v3.2-1B-Instruct) | Genie w4a16, ctx 4,096 vs MTK 1,024; prompt length unpublished; not like-for-like \[UNVERIFIED\] |

#### 1.8 llama3.2-3B-Instruct

**Setup**

- model: llama3.2-3B-Instruct
- variant/precision: ctx 1,024; symmetric W4, A16, INT16 KV
- runner: llm_cmdline_tool
- date: 2026-11-26
- setup: package llama3.2-3b (G720 and G5100 listed; our cross-vendor anchor); 1,024-token cache, 128-token chunk; symmetric 4-bit weights, 16-bit activations, INT16 KV; `--preformatter QwenNoInput` (MTK's choice), 10 sample prompts, `-m 512`; stop list 128001 only (see the notes below); tool-page runs with both templates; deviation run with `--preformatter Llama3NoInput`. IQ9: [card](https://huggingface.co/qualcomm/Llama-v3.2-3B-Instruct) · Jetson: [JetPack 6.2 blog](https://developer.nvidia.com/blog/nvidia-jetpack-6-2-brings-super-mode-to-nvidia-jetson-orin-nano-and-jetson-orin-nx-modules/).
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- recreate_stop_list: copy the package's Yocto config, enable MTK's commented-out list \[128001, 128008, 128009\], rerun MTK's script with each template; compare cap hits, time per answer and decode.
- recreate_template: run MTK's script as shipped, then again with `--preformatter Llama3NoInput`; compare speed and answers.
- results_file: `team/results/llama3.2-3b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 10.55 (10.54–10.56) | tok/s | 10.36 | +1.8 | 10.45 | −1.0 %; +0.8 % vs MTK | MTK's script applies the Qwen (ChatML) template to a Llama 3 model; the literal run is the record. G5100 run: when we have a board. |
| A1 Decode, prompt-level mean | 10.55 (10.42–10.61) | tok/s | 10.36 | +1.8 | 10.45 | −0.9 % |  |
| A1 Decode, Llama3NoInput deviation | 10.54 (10.52–10.57) | tok/s | 10.36 | +1.7 | 10.43 | −1.0 % | Real prompt tokens 46–58 → 15–28; speed change ≤0.2 %; answers differ. |
| A1 Decode, tool-page run | 10.58 | tok/s | 10.36 | +2.1 | 10.44 | −1.4 % |  |
| A1 Decode, tool-page, Llama3NoInput deviation | 10.59 | tok/s | 10.36 | +2.2 | 10.36 | −2.2 % |  |
| A2 Prefill, real tokens | 64.9 (53.6–67.9) | tok/s | not published |  | 64.3 | −1.0 % |  |
| A2 Prefill, real tokens, Llama3NoInput deviation | 29.8 (17.6–32.8) | tok/s | not published |  |  |  |  |
| A3 Prefill, Prompt Mode (record) | 149.44 (149.24–149.57) | tok/s | 153.56 | −2.7 | 147.93 | −1.0 %; −3.7 % vs MTK |  |
| A3 Prefill, Prompt Mode, prompt-level mean | 149.46 (148.45–150.31) | tok/s | 153.56 | −2.7 |  |  |  |
| A3 Prefill, Prompt Mode, Llama3NoInput deviation | 149.67 (149.65–149.70) | tok/s | 153.56 | −2.5 | 148.55 | −0.8 % |  |
| A3 Prefill, Prompt Mode, tool-page run | 150.25 | tok/s | 153.56 | −2.2 | 148.71 | −1.0 % |  |
| A3 Prefill, Prompt Mode, tool-page, Llama3NoInput deviation | 150.22 | tok/s | 153.56 | −2.2 | 148.25 | −1.3 % |  |
| A5 TTFT, runner-reported | 858.7 (852.0–874.7) | ms | not published |  | 867.5 | +1.0 % |  |
| A6 TTFT, wall-clock per prompt | 1,606 (1,563–1,636) | ms |  |  | 1,614 | +0.5 % |  |
| A6 TTFT, from process start, warm | 3,007 (2,998–3,021) | ms |  |  | 3,080 | +2.4 % |  |
| A6 TTFT, from process start, cold (n = 1) | 4,593 | ms |  |  | 4,484 | −2.4 % |  |
| A7-obs Observed time per answer, suite mean (cap-bound: 30/30 hit the 512 cap) | 50.1 (49.9–50.8) | s |  |  | 50.6 | +1.0 % | 512 tokens at \~10.5 tok/s + TTFT. The package stops only on 128001; MTK's own list \[128001, 128008, 128009\] is commented out. The 1B package ships the full list (likely packaging slip \[UNVERIFIED\]). |
| A7-obs Observed time per answer, suite mean, deviation (cap-bound: 30/30 hit the 512 cap) | 50.2 | s |  |  |  |  |  |
| A8 Init, warm | 1.20 | s |  |  | 1.24 | +3.3 % |  |
| A8 Init, cold (n = 1) | 2.07 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.75 (0.70–0.76) | s |  |  | 0.7465 | −0.1 % |  |
| A9 CPU avg | 5.5 | % |  |  | 6.0 | +0.49 pp |  |
| A9 CPU peak | 16.0 | % |  |  | 17.4 | +1.43 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.01 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 96.1 (93.6–98.3) | % |  |  | 93.1 | −3.1 % |  |
| A12 MemAvailable drop | 3,661 (3,650–3,670) | MiB |  |  | 3,665 | +0.1 % |  |
| A12 Runner peak RSS | 1,672.8 (1,670.5–1,674.0) | MiB |  |  | 1,691.5 | +1.1 % |  |
| A13 Package size | 4,029.4 | MB |  |  | 4,029.4 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 39.3 | °C |  |  | 40.3 | +1.00 °C |  |
| A16 SoC temp max | 44.3 | °C |  |  | 45.7 |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| MTK G5100 (published) | A1 Decode (record) | 26.57 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A3 Prefill, Prompt Mode (record) | 824.49 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| Qualcomm IQ9 | A1 Decode (record) | 16.8 | tok/s | [Qualcomm card](https://huggingface.co/qualcomm/Llama-v3.2-3B-Instruct) | Genie w4a16, ctx 4,096 vs MTK 1,024; prompt length unpublished; not like-for-like \[UNVERIFIED\] |
| Jetson Orin Nano Super | A1 Decode (record) | 43.1 | tok/s | [JetPack 6.2 blog](https://developer.nvidia.com/blog/nvidia-jetpack-6-2-brings-super-mode-to-nvidia-jetson-orin-nano-and-jetson-orin-nx-modules/) | INT4 via MLC, input/output lengths not stated; indicative; not in the TRT table |
| Jetson Orin NX 8GB | A1 Decode (record) | 46.5 | tok/s | [JetPack 6.2 blog](https://developer.nvidia.com/blog/nvidia-jetpack-6-2-brings-super-mode-to-nvidia-jetson-orin-nano-and-jetson-orin-nx-modules/) | Super mode |

### VLMs

#### 1.9 Qwen3-VL-2B

**Setup**

- model: Qwen3-VL-2B
- variant/precision: AI Hub package; ctx 1,024; W4A16, INT16 KV
- runner: mllm_llava
- date: 2026-11-26
- setup: package qwen3vl-2b (AI Hub), mllm\_llava; 1,024-token cache; 4-bit weights / 16-bit activations, INT16 KV; the package's `demo.jpeg` (2,048×1,365, resized to 384×384 = 144 image tokens) and Chinese sample prompt "请描述下这张图片" ("please describe this picture"): 159 prompt tokens; `--preformatter Qwen3VLNoInput`, `-m 128`. IQ9: [card](https://huggingface.co/qualcomm/Qwen3-VL-2B-Instruct) · Jetson: [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html). (source: MediaTek AI Hub package; NDA status unconfirmed)
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- recreate_vit_gap: run MTK's AI Hub qwen3vl-2b package with its own script (mllm\_llava, Qwen3VLNoInput, the package's image and Chinese sample prompt, `-m 128`); read the runner's vision time.
- recreate_prompt_definition: run each VLM package's own script; record both runner lines, "Prompt Mode" (prefill only) and "Prompt Mode (incl. vision)"; compare each with MTK's G720 table (diagram below).
- results_file: `team/results/qwen3-vl-2b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 14.64 (14.63–14.65) | tok/s | 14.43 | +1.5 | 14.35 | −2.0 %; −0.6 % vs MTK | G5100 run: when we have a board. |
| A1 Decode, cold (n = 1) | 13.95 | tok/s | 14.43 | −3.3 | 13.88 | −0.5 % |  |
| A2 Prefill, real tokens | 208.1 (207.4–209.2) | tok/s | not published |  | 203.7 | −2.1 % |  |
| A3 Prefill, Prompt Mode (record) | 335.10 (333.95–336.88) | tok/s | 199.75 | +67.8, not like-for-like: MTK method \[UNVERIFIED\] | 327.94 | −2.1 %; +64.2 % vs MTK | MTK's 199.75 is within 1.1 % of the MB US incl.-vision line (202.0): a different runner build or definition is possible \[UNVERIFIED\]. MTK's prompt language and length \[UNVERIFIED\]. On our MediaTek question list (not yet sent). |
| A3 Prefill, incl. vision | 202.0 (201.6–202.6) | tok/s | 199.75 | +1.1 | 198.8 | −1.6 % |  |
| A4 ViT / image encode | 503.4 (502.5–504.2) | ms | 430 | +17 (slower; outside ±5 %) | 507.1 | +0.7 %; +17.9 % vs MTK | Cause of the gap \[UNVERIFIED\]. |
| A5 TTFT, runner-reported | 1,271.8 (1,267.8–1,274.0) | ms | not published |  | 1,292.4 | +1.6 % |  |
| A5-ref Jetson prefill, 2,048 tokens (not TTFT) | not measured: different prompt length | ms |  |  |  |  |  |
| A6 TTFT, wall-clock per prompt | 1,670 (1,652–1,696) | ms |  |  | 1,828 | +9.5 %, outside ±5 % |  |
| A6 TTFT, from process start, warm | 2,427 (2,405–2,459) | ms |  |  | 2,742 | +12.9 %, outside ±5 % |  |
| A6 TTFT, from process start, cold (n = 1) | 3,638 | ms |  |  | 3,656 | +0.5 % |  |
| A7-obs Observed time per answer, suite mean | 9.66 (9.65–9.70) | s |  |  | 9.98 | +3.3 % |  |
| A8 Init, warm | 0.56 | s |  |  | 0.73 | +30.4 %, outside ±5 % |  |
| A8 Init, cold (n = 1) | 1.28 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.396 (0.379–0.414) | s |  |  | 0.536 | +35.5 %, outside ±5 % |  |
| A9 CPU avg | 7.4 | % |  |  | 8.2 | +0.76 pp |  |
| A9 CPU peak | 20.6 | % |  |  | 22.6 | +1.98 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.02 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 88.9 (88.7–89.0) | % |  |  | 85.7 | −3.6 % |  |
| A12 MemAvailable drop | 2,051 (2,048–2,056) | MiB |  |  | 2,041 | −0.5 % |  |
| A12 Runner peak RSS | 1,386.7 (1,362.5–1,433.7) | MiB |  |  | 1,299.2 | −6.3 %, outside ±5 % |  |
| A13 Package size | 3,189.9 | MB |  |  | 3,189.9 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 38.9 | °C |  |  | 39.0 | +0.09 °C |  |
| A16 SoC temp max | 42.0 | °C |  |  | 43.4 |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| MTK G5100 (published) | A1 Decode (record) | 39.89 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A3 Prefill, Prompt Mode (record) | 778.93 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A4 ViT / image encode | 280 | ms | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| Qualcomm IQ9 |  | no figure |  | [Qualcomm card](https://huggingface.co/qualcomm/Qwen3-VL-2B-Instruct) | no NPU/Genie figure for IQ-9075; only GeniEX llama.cpp q4\_0, ctx 512: 16.7 / 36.3 / 39.3 tok/s, 3 unlabelled; not comparable |
| Jetson Orin Nano | A1 Decode (record) | 32.3 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 292-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson Orin Nano | A2 Prefill, real tokens | 2,014 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin Nano | A4 ViT / image encode | 141.3 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin Nano | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 1,017 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A1 Decode (record) | 52.6 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 292-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson Orin NX | A2 Prefill, real tokens | 2,694 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A4 ViT / image encode | 77.1 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 760 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A1 Decode (record) | 88.7 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 292-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson AGX Orin | A2 Prefill, real tokens | 6,863 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A4 ViT / image encode | 36.2 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 298 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A1 Decode (record) | 135.3 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 292-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson Thor | A2 Prefill, real tokens | 14,092 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A4 ViT / image encode | 11.7 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 145 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |

**Diagram: VLM prompt speed: counting the image step or not changes the number** (converted from the doc's drawing)

```mermaid
flowchart LR
    S1["1. Image step (ViT)<br/>image → image tokens<br/>Qwen3-VL-2B: 503 ms (item A-1)"] --> S2["2. Prompt step (prefill)<br/>image tokens + text question<br/>read by the model all at once"]
    S2 --> S3["3. Answer step (decode)<br/>answer written token by token<br/>= the decode tok/s figure"]
    P1(["Prompt Mode (prefill only)<br/>prompt slots ÷ step 2 time<br/>Qwen3-VL-2B: 335.10 tok/s"]) -.->|covers step 2| S2
    P2(["Prompt Mode (incl. vision)<br/>the same prompt slots ÷ (step 1 + step 2) time<br/>Qwen3-VL-2B: ~202–203 tok/s"]) -.->|covers steps 1 + 2| S1
    P2 -.-> S2
```

In words: a VLM answer has three steps, image (ViT), prompt (prefill) and answer (decode). "Prompt Mode (prefill only)" divides the prompt slots by the step-2 time (Qwen3-VL-2B: 335.10 tok/s). "Prompt Mode (incl. vision)" divides the same slots by the step 1 + step 2 time (Qwen3-VL-2B: ~202–203 tok/s).

#### 1.10 Qwen3-VL-4B

**Setup**

- model: Qwen3-VL-4B
- status: MTK lists it but has no G720 package; the G5100 package fails to load on G720 (v26.0); our own build is scoped, not built.

#### 1.11 Gemma4-E2B

**Setup**

- model: Gemma4-E2B
- variant/precision: ctx 1,024; W4A16, INT8 KV
- runner: package's own mllm_llava, with the 873f2dd Neuron 8.2.16 runtime libraries
- date: 2026-11-26
- setup: package gemma4-e2b (the G5100 package gemma4-e2b-gp5100 was not run); 1,024-token cache, 4-bit weights / 16-bit activations, INT8 KV; the package's `demo.jpeg` and "Describe this image.": 289 prompt tokens; `--preformatter Gemma4NoInput` (valid here), `-m 512`. IQ9: [card](https://huggingface.co/qualcomm/Gemma-4-E2B-it) · Jetson: [AI Lab](https://www.jetson-ai-lab.com/models/gemma4-e2b) · [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html).
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- results_file: `team/results/gemma4-e2b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 11.20 (11.19–11.20) | tok/s | 10.67 | +4.97 (just inside ±5 %) | 10.89 | −2.7 %; +2.1 % vs MTK | G5100 run: when we have a board. |
| A1 Decode, cold (n = 1) | 11.04 | tok/s | 10.67 | +3.5 | 10.76 | −2.6 % |  |
| A2 Prefill, real tokens | 167.0 (167.0–167.1) | tok/s | not published |  | 166.4 | −0.3 % |  |
| A3 Prefill, Prompt Mode (record) | 221.93 (221.85–222.04) | tok/s | 128.00 | +73.4, not like-for-like: MTK method \[UNVERIFIED\] | 221.16 | −0.3 %; +72.8 % vs MTK | MTK's 128.00 numerically matches the MB US incl.-vision line (128.67, +0.5 %); MTK's definition \[UNVERIFIED\]. On our MediaTek question list (not yet sent). |
| A3 Prefill, incl. vision | 128.67 (128.53–128.93) | tok/s | 128.00 | +0.5 | 128.16 | −0.4 % |  |
| A4 ViT / image encode | 1,254.1 (1,248.9–1,256.8) | ms | 1,250 | +0.3 | 1,259.9 | +0.5 %; +0.8 % vs MTK |  |
| A5 TTFT, runner-reported | 2,985.1 (2,979.1–2,988.5) | ms | not published |  | 2,997.1 | +0.4 % |  |
| A6 TTFT, wall-clock per prompt | 3,020 (3,016–3,026) | ms |  |  | 3,032 | +0.4 % |  |
| A6 TTFT, from process start, warm | 3,667 (3,649–3,697) | ms |  |  | 3,758 | +2.5 % |  |
| A6 TTFT, from process start, cold (n = 1) | 4,272 | ms |  |  | 4,261 | −0.3 % |  |
| A7-obs Observed time per answer, suite mean | 23.5 (23.47–23.48) | s |  |  | 24.1 | +2.5 % | \~230 tokens at 11.2 tok/s, so the answer stops before the cap \[UNVERIFIED inference\]. |
| A8 Init, warm | 0.50 (0.48–0.53) | s |  |  | 0.57 | +14.0 %, outside ±5 % |  |
| A8 Init, cold (n = 1) | 1.03 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.0347 (0.0284–0.0388) | s |  |  | 0.0348 | +0.2 % |  |
| A9 CPU avg | 5.9 | % |  |  | 6.3 | +0.47 pp |  |
| A9 CPU peak | 14.8 | % |  |  | 17.1 | +2.25 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.01 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 94.1 (94.1–94.2) | % |  |  | 92.0 | −2.2 % |  |
| A12 MemAvailable drop | 1,859 (1,856–1,861) | MiB |  |  | 1,858 | −0.0 % |  |
| A12 Runner peak RSS | 1,157.9 (1,157.2–1,159.1) | MiB |  |  | 1,154.8 | −0.3 % |  |
| A13 Package size, total | 6,873.0 | MB |  |  | 6,873.0 | +0.0 %; identical package files |  |
| A13 Package size, per-layer embedding table (FP16) | 4,697.6 | MB |  |  |  |  |  |
| A13 Package size, token embedding table (FP16) | 805.3 | MB |  |  |  |  |  |
| A13 Package size, language model (NPU files + shared weights) | 1,178.2 | MB |  |  |  |  |  |
| A13 Package size, vision encoder | 155.2 | MB |  |  |  |  |  |
| A16 SoC temp avg | 38.1 | °C |  |  | 37.9 | −0.21 °C |  |
| A16 SoC temp max | 40.9 | °C |  |  | 42.3 |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| MTK G5100 (published) | A1 Decode (record) | 27.48 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A3 Prefill, Prompt Mode (record) | 654.78 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A4 ViT / image encode | 410 | ms | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| Qualcomm IQ9 |  | no figure |  | [Qualcomm card](https://huggingface.co/qualcomm/Gemma-4-E2B-it) | no NPU/Genie figure for IQ-9075; only GeniEX llama.cpp q4\_0, ctx 512: 12.8–24.1 tok/s, 3 unlabelled; not comparable |
| Jetson Orin Nano | A1 Decode (record) | 21.3 | tok/s | [Jetson AI Lab](https://www.jetson-ai-lab.com/models/gemma4-e2b) | Jetson AI Lab, llama.cpp, standard decoding; no workload or quantisation stated, as posted; not in the TRT table; indicative |
| Jetson AGX Orin | A1 Decode (record) | 51 | tok/s | [Jetson AI Lab](https://www.jetson-ai-lab.com/models/gemma4-e2b) | Jetson AI Lab, vLLM, standard decoding; 38.3 on llama.cpp; no workload or quantisation stated, as posted; not in the TRT table; indicative |
| Jetson Thor | A1 Decode (record) | 110.9 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT runtime table, gemma-4-E2B-it, INT4 AWQ / FP16, batch 1, 292-token prompt; 69.4 on vLLM per Jetson AI Lab; indicative |
| Jetson Thor | A4 ViT / image encode | 16.7 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |

#### 1.12 Qwen3.5-2B

**Setup**

- model: Qwen3.5-2B
- variant/precision: AI Hub package; ctx 1,024; W8A16, INT8 KV
- runner: package's own mllm_llava, with the 873f2dd Neuron 8.2.16 runtime libraries
- date: 2026-11-26
- setup: package qwen3.5-2b; AI Hub package: 1,024-token cache, 8-bit weights / 16-bit activations, INT8 KV; hybrid text tower, 6 full-attention + 18 linear-attention layers; the package's `bee.jpg` (800×533, resized to 384×384) and "Describe this image": 161 prompt tokens; `--preformatter Qwen3NoInputNoThink`, `-m 512`. IQ9: [card](https://huggingface.co/qualcomm/Qwen3.5-2B) · Jetson: [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html).
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- results_file: `team/results/qwen3.5-2b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 9.19 (9.13–9.30) | tok/s | 9.26 | −0.8 | 9.17 | −0.3 %; −1.0 % vs MTK | G5100 run: when we have a board. |
| A1 Decode, cold (n = 1) | 9.05 | tok/s | 9.26 | −2.3 | 8.96 | −1.0 % |  |
| A2 Prefill, real tokens | 158.5 (158.4–158.7) | tok/s | not published |  | 157.6 | −0.6 % |  |
| A3 Prefill, Prompt Mode (record) | 252.06 (251.87–252.32) | tok/s | 250.80 | +0.5 | 250.63 | −0.6 %; −0.1 % vs MTK |  |
| A3 Prefill, incl. vision | 157.9 (157.7–158.3) | tok/s |  |  | 156.9 | −0.7 % |  |
| A4 ViT / image encode | 605.5 (601.0–609.2) | ms | 610 | −0.7 | 610.3 | +0.8 %; +0.1 % vs MTK |  |
| A5 TTFT, runner-reported | 1,625.4 (1,621.2–1,628.0) | ms | not published |  | 1,636.4 | +0.7 % |  |
| A5-ref Jetson prefill, 2,048 tokens (not TTFT) | not measured: different prompt length | ms |  |  |  |  |  |
| A6 TTFT, wall-clock per prompt | 1,673 (1,669–1,680) | ms |  |  | 1,677 | +0.2 % |  |
| A6 TTFT, from process start, warm | 2,772 (2,730–2,803) | ms |  |  | 2,829 | +2.1 % |  |
| A6 TTFT, from process start, cold (n = 1) | 3,686 | ms |  |  | 3,681 | −0.1 % |  |
| A7-obs Observed time per answer, suite mean | 35.0 (34.6–35.2) | s |  |  | 35.1 | +0.3 % | \~35 s at 9.2 tok/s ≈ 320 tokens, so the answer stops before the cap \[UNVERIFIED inference\]. |
| A8 Init, warm | 0.79 (0.76–0.81) | s |  |  | 0.85 | +7.6 %, outside ±5 % |  |
| A8 Init, cold (n = 1) | 1.65 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.0437 (0.0424–0.0462) | s |  |  | 0.0398 | −9.0 %, outside ±5 % |  |
| A9 CPU avg | 5.6 | % |  |  | 6.8 | +1.16 pp |  |
| A9 CPU peak | 25.4 | % |  |  | 25.3 | −0.09 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.02 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 94.9 (94.3–96.0) | % |  |  | 94.8 | −0.1 % |  |
| A12 MemAvailable drop | 2,505 (2,503–2,507) | MiB |  |  | 2,509 | +0.2 % |  |
| A12 Runner peak RSS | 498.8 (498.8–499.0) | MiB |  |  | 499.5 | +0.1 % | runner RSS is far below the MemAvailable drop, probably NPU buffers outside RSS \[UNVERIFIED\]. |
| A13 Package size | 3,263.5 | MB |  |  | 3,263.5 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 38.6 | °C |  |  | 38.6 | +0.01 °C |  |
| A16 SoC temp max | 43.4 | °C |  |  | 43.0 |  |  |
| A17 Output vs MTK's package criterion ("description mentions a bee"; no reference text) | PASS: describes cosmos flowers and a bumblebee |  |  |  |  |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| MTK G5100 (published) | A1 Decode (record) | 21.54 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A3 Prefill, Prompt Mode (record) | 527.90 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A4 ViT / image encode | 160 | ms | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| Qualcomm IQ9 |  | no figure |  | [Qualcomm card](https://huggingface.co/qualcomm/Qwen3.5-2B) | no NPU/Genie figure for IQ-9075; only GeniEX llama.cpp q4\_0, ctx 512: 14.1 / 31.1 / 35.6 tok/s, 3 unlabelled; not comparable |
| Jetson Orin Nano | A1 Decode (record) | 29.1 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 296-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson Orin Nano | A2 Prefill, real tokens | 1,086 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin Nano | A4 ViT / image encode | 133.4 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin Nano | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 1,885.6 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A1 Decode (record) | 47.3 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 296-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson Orin NX | A2 Prefill, real tokens | 1,745 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A4 ViT / image encode | 72.6 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 1,173.4 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A1 Decode (record) | 81.7 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 296-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson AGX Orin | A2 Prefill, real tokens | 2,839 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A4 ViT / image encode | 34.3 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 721.4 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A1 Decode (record) | 122.8 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 296-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson Thor | A2 Prefill, real tokens | 13,499 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A4 ViT / image encode | 10.9 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 151.7 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |

#### 1.13 Qwen3.5-4B

**Setup**

- model: Qwen3.5-4B
- variant/precision: ctx 1,024; W4A16, INT8 KV
- runner: package's own mllm_llava, with the 873f2dd Neuron 8.2.16 runtime libraries
- date: 2026-11-26
- setup: package qwen3.5-4b; 1,024-token cache, 4-bit weights / 16-bit activations, INT8 KV; hybrid text tower, 8 full-attention + 24 linear-attention layers; the package's `bee.jpg` (800×533, resized to 384×384) and "Describe this image"; `--preformatter Qwen3NoInputNoThink`, `-m 512`. Jetson: [AI Lab](https://www.jetson-ai-lab.com/models/qwen3-5-4b) · [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html).
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- results_file: `team/results/qwen3.5-4b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 6.83 (6.79–6.87) | tok/s | 6.87 | −0.6 | 6.74 | −1.4 %; −1.9 % vs MTK | IQ9: no Qualcomm figure; Qualcomm's Hugging Face models list only Qwen3.5-0.8B and Qwen3.5-2B. G5100 run: when we have a board. |
| A1 Decode, cold (n = 1) | 6.73 | tok/s | 6.87 | −2.0 | 6.72 | −0.2 % |  |
| A2 Prefill, real tokens | 61.3 (61.2–61.3) | tok/s | not published |  | 60.8 | −0.8 % |  |
| A3 Prefill, Prompt Mode (record) | 97.40 (97.24–97.49) | tok/s | 97.20 | +0.2 | 96.66 | −0.8 %; −0.6 % vs MTK |  |
| A3 Prefill, incl. vision | 79.2 (79.2–79.3) | tok/s |  |  | 78.4 | −1.0 % |  |
| A4 ViT / image encode | 602.4 (596.1–608.2) | ms | 610 | −1.2 | 615.2 | +2.1 %; +0.8 % vs MTK |  |
| A5 TTFT, runner-reported | 3,235.0 (3,233.1–3,238.4) | ms | not published |  | 3,268.2 | +1.0 % |  |
| A5-ref Jetson prefill, 2,048 tokens (not TTFT) | not measured: different prompt length | ms |  |  |  |  |  |
| A6 TTFT, wall-clock per prompt | 3,310 (3,308–3,311) | ms |  |  | 3,343 | +1.0 % |  |
| A6 TTFT, from process start, warm | 4,583 (4,523–4,690) | ms |  |  | 4,660 | +1.7 % |  |
| A6 TTFT, from process start, cold (n = 1) | 5,468 | ms |  |  | 5,516 | +0.9 % |  |
| A7-obs Observed time per answer, suite mean | 54.5 (54.3–54.8) | s |  |  | 55.3 | +1.4 % | \~54.5 s at 6.8 tok/s ≈ 350 tokens after TTFT, so the answer stops before the cap \[UNVERIFIED inference\]. |
| A8 Init, warm | 0.96 (0.90–1.05) | s |  |  | 1.01 | +5.2 %, outside ±5 % |  |
| A8 Init, cold (n = 1) | 1.80 | s |  |  |  |  |  |
| A8 Prefill→decode swap | 0.0746 (0.0712–0.0778) | s |  |  | 0.0744 | −0.3 % |  |
| A9 CPU avg | 5.3 | % |  |  | 6.3 | +0.97 pp |  |
| A9 CPU peak | 28.6 | % |  |  | 29.0 | +0.43 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A10 GPU peak | 0.02 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 95.2 (94.8–95.7) | % |  |  | 94.3 | −0.9 % |  |
| A12 MemAvailable drop | 3,031 (3,014–3,056) | MiB |  |  | 3,035 | +0.1 % |  |
| A12 Runner peak RSS | 447.4 (424.7–461.1) | MiB |  |  | 429.4 | −4.0 % | runner RSS far below the MemAvailable drop, probably NPU buffers outside RSS \[UNVERIFIED\]. |
| A13 Package size | 3,759.2 | MB |  |  | 3,759.2 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 38.2 | °C |  |  | 38.5 | +0.26 °C |  |
| A16 SoC temp max | 39.8 | °C |  |  | 43.1 |  |  |
| A17 Output vs MTK's package criterion ("description mentions a bee"; no reference text) | PASS: describes a pink cosmos flower with "a busy bee" |  |  |  |  |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| MTK G5100 (published) | A1 Decode (record) | 16.13 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A3 Prefill, Prompt Mode (record) | 280.23 | tok/s | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| MTK G5100 (published) | A4 ViT / image encode | 160 | ms | [MTK AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) |  |
| Jetson Orin Nano | A1 Decode (record) | 10.2 | tok/s | [Jetson AI Lab](https://www.jetson-ai-lab.com/models/qwen3-5-4b) | Jetson AI Lab, llama.cpp, "SPEED-Bench 2K input · 128 output tokens"; concurrency and quantisation not stated, as posted; not in the TRT table; indicative |
| Jetson Orin NX | A1 Decode (record) | 26.8 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 296-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson Orin NX | A2 Prefill, real tokens | 738 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A4 ViT / image encode | 73.3 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Orin NX | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 2,775.8 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A1 Decode (record) | 46.1 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 296-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson AGX Orin | A2 Prefill, real tokens | 1,495 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A4 ViT / image encode | 34.3 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson AGX Orin | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 1,369.8 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A1 Decode (record) | 69.5 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) | TRT, INT4 AWQ / FP16; A4 from runtime table, 296-token prompt; rest llm\_bench, ViT excluded; indicative |
| Jetson Thor | A2 Prefill, real tokens | 5,515 | tok/s | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A4 ViT / image encode | 11.0 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |
| Jetson Thor | A5-ref Jetson prefill, 2,048 tokens (not TTFT) | 371.4 | ms | [TRT Edge-LLM](https://nvidia.github.io/TensorRT-Edge-LLM/0.11.1/user_guide/performance/performance-benchmarks.html) |  |

### ASR models

MTK offers these for Genio 360–720 only; none for G5100 yet.

#### 1.14 Whisper-base (8w16a)

**Setup**

- model: Whisper-base
- variant/precision: 8w16a
- runner: asr_cmdline_tool
- date: 2026-11-25
- setup: "8w16a" (from the name; INT16 boundary types in the config); MTK's clip 00.wav, 16 kHz mono, \~14.9 s (derived from 238,720 samples); MTK latency = WAV loaded → encoder done; asr\_cmdline\_tool; SDK not published; mean (min–max) of 3 runs. IQ9: [card](https://huggingface.co/qualcomm/Whisper-Base).
- g5100_published: not offered
- delta_source: delta_pct for encoder and decode comes from `team/results/whisper-base-8w16a.md` (the doc table has no delta column)
- runner_detail: prebuilts 873f2dd (llmsdk/8) with its Neuron 8.2.16 runtime; MTK's package command (asr\_cmdline\_tool, sample clip 00.wav).
- results_file: `team/results/whisper-base-8w16a.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| Encoder (WAV loaded → encoder done) | 161.7 (147.08–174.73) | ms | 160.6 | +0.7 | 174.5 | +8.0 %, outside ±5 %; not like-for-like: v26.0 captured with first harness | MTK's latency definition: [MTK ASR tool page](https://genio.mediatek.com/doc/iot-aihub/ai_hub/supported_os/yocto/litert_gai/asr_cmdline_tool.html). 3-run mean within ±5 %; single runs span 147.08–174.73 ms, so some fall outside 5 % of 160.6 ms. Like-for-like \[UNVERIFIED\]: MTK publishes no image or runner build. IQ9 is float on the NPU vs MTK's 8w16a; Qualcomm encoder time = time to first token. No Jetson numbers. |
| Decode | 173.8 (173.77–173.89) | tok/s | 174.8 | −0.6 | 169.0 | −2.8 %; −3.3 % vs MTK; not like-for-like: v26.0 captured with first harness | Transcript (55 tokens, stops on EOS) matches MTK's expected text word for word. IQ9 decode derived from 4.89 ms per token. |
| TTFT (encoder + forced prefix) | 184.9 (170.2–198.0) | ms | not published |  | 198.5 | +7.4 %, outside ±5 %; not like-for-like: v26.0 captured with first harness |  |
| Memory: MemAvailable drop (not model memory) | 168 | MiB | not published |  | 170 | not comparable: v26.0 captured with first harness | Drop to its minimum during the run (4 Hz samples). |

**Comparison**

| platform | metric | value | unit | source |
|---|---|---|---|---|
| Qualcomm IQ9 | Encoder (WAV loaded → encoder done) | 51.3 | ms | [Qualcomm card](https://huggingface.co/qualcomm/Whisper-Base) |
| Qualcomm IQ9 | Decode | \~204 (derived) | tok/s | [Qualcomm card](https://huggingface.co/qualcomm/Whisper-Base) |

#### 1.15 Qwen3-ASR-0.6B

**Setup**

- model: Qwen3-ASR-0.6B
- variant/precision: cache 2,048; FP16 inputs, outputs, KV; quant not published
- runner: asr_cmdline_tool qwen3-asr
- date: 2026-11-26
- setup: quant not published; MTK names clip 400.wav (length not published); our image has no ASR runner, so `asr_cmdline_tool` from prebuilts 873f2dd (Yocto branch of MTK's script); prompt batch 256, cache 2,048; FP16 inputs, outputs, KV; MTK's sample clip, 16 kHz mono, 9.30 s (148,800 samples) → 121 audio tokens; 136-token prompt (121 audio + 15 template); `asr_cmdline_tool qwen3-asr`, `-m 200`. [ASR tool page](https://genio.mediatek.com/doc/iot-aihub/ai_hub/supported_os/yocto/litert_gai/asr_cmdline_tool.html) · IQ9: [card](https://huggingface.co/qualcomm/Qwen3-ASR-0.6B). (source: MediaTek AI Hub package; NDA status unconfirmed)
- rows_asr: A3 Prompt Mode includes the audio encoder · runner TTFT = encoder + prefill + first decode · A7-obs = whole process.
- g5100_published: not listed
- mb_us_only: rows from A6 on: MB US run only; no vendor publishes these rows unless the row says so
- results_file: `team/results/qwen3-asr-0.6b.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | delta_pct | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|---|
| A1 Decode (record) | 7.57 (7.55–7.59) | tok/s | 7.1 | +6.6 (outside ±5 %) | 7.45 | −1.6 %; +4.9 % vs MTK | Outside ±5 % across MTK's rounding interval. MTK's run count, warm/cold state and aggregation \[UNVERIFIED\]; its public example is one run at 7.1084; the MB US warm-up and cold runs (7.27 / 7.30) sit closer to it. No NVIDIA-published Jetson figure in the TRT table. |
| A1 Decode, vs MTK's rounding interval | 7.57 | tok/s | 7.05–7.15 | +5.9 to +7.4 |  |  |  |
| A1 Decode, [MTK's public single-run example (ASR tool page)](https://genio.mediatek.com/doc/iot-aihub/ai_hub/supported_os/yocto/litert_gai/asr_cmdline_tool.html) | 7.57 | tok/s | 7.1084 | +6.5 |  |  |  |
| A1 Decode, cold (n = 1) | 7.30 | tok/s | 7.1 | +2.8 | 7.25 | −0.7 % |  |
| A3 Prefill, Prompt Mode incl. audio encoder (record) | 127.46 (127.45–127.46) | tok/s | 127.6 (no unit) | −0.1 | 124.85 | −2.0 %; −2.2 % vs MTK | Includes the audio encoder; MTK's "127.6" has no unit, definition \[UNVERIFIED\]. The 1,067 ms "prefill incl. audio encoder" is a different quantity from B1 (encoder alone). |
| A3 Prefill, Prompt Mode, cold (n = 1) | 125.74 | tok/s | 127.6 | −1.5 | 124.96 | −0.6 % |  |
| A5 TTFT, runner-reported | 1,135.4 (1,134.5–1,137.0) | ms | not published |  | 1,160.9 | +2.2 % |  |
| A6 TTFT, from process start, warm | 1,722 (1,700–1,738) | ms |  |  | 1,743 | +1.2 % |  |
| A6 TTFT, from process start, cold (n = 1) | 2,034 | ms |  |  | 2,022 | −0.6 % |  |
| A7-obs Observed time per answer, whole process | 5.66 (5.64–5.68) | s |  |  | 5.81 | +1.8 %; vs v26.0 re-parse 5.71 |  |
| A8 Init, warm | 0.37 (0.35–0.38) | s |  |  | 0.36 | −2.7 % |  |
| A8 Init, cold (n = 1) | 0.61 | s |  |  | 0.61 | −0.2 % |  |
| A8 Prefill→decode swap | 0.031 (0.028–0.035) | s |  |  | 0.027 | −11.0 %; range 0.023–0.033; read from the runner's log lines, which the common parser does not extract |  |
| A9 CPU avg | 7.9 | % |  |  | 9.1 | +1.19 pp | only \~6 samples per run (\~6 s each). |
| A9 CPU peak | 18.5 | % |  |  | 21.0 | +2.55 pp |  |
| A10 GPU | 0.0 | % |  |  | 0.0 |  |  |
| A11 NPU busy, proxy | 87.1 (86.8–87.5) | % |  |  | 87.4 | +0.3 % |  |
| A12 MemAvailable drop | 1,524 (1,518–1,528) | MiB |  |  | 1,522 | −0.1 % |  |
| A12 Runner peak RSS | 711.6 (593.5–771.4) | MiB |  |  | 737.6 | +3.7 % |  |
| A13 Package size | 1,105.4 | MB |  |  | 1,105.4 | +0.0 %; identical package files |  |
| A16 SoC temp avg | 37.1 | °C |  |  | 37.1 | −0.07 °C |  |
| A16 SoC temp max | 38.2 | °C |  |  | 37.8 |  |  |
| A17 Output vs [MTK's published expected output](https://genio.mediatek.com/doc/iot-aihub/ai_hub/supported_os/yocto/litert_gai/asr_cmdline_tool.html#expected-output) on the tool page | matches word for word |  |  |  | transcript byte-identical to v26.0 |  | Transcript: "Everywhere that slave morality gains the ascendancy, language shows a tendency to approximate the significations of the word good and stupid." |
| B1 Audio encoder | 408.8 (408.6–409.0) | ms |  |  | 412.8 | +1.0 % |  |
| B1 Audio encoder, cold (n = 1) | 404.9 | ms |  |  | 404.9 | +0.0 % |  |
| B2 Real-time factor, whole process (5.66 s / 9.30 s clip) | 0.61 |  |  |  |  |  |  |
| B2 Real-time factor, excluding the 0.37 s init | 0.57 |  |  |  |  |  |  |
| B3 WER vs [MTK's published expected output](https://genio.mediatek.com/doc/iot-aihub/ai_hub/supported_os/yocto/litert_gai/asr_cmdline_tool.html#expected-output) | 0 |  |  |  |  |  |  |

**Comparison**

| platform | metric | value | unit | source | notes |
|---|---|---|---|---|---|
| Qualcomm IQ9 |  | no figure |  | [Qualcomm card](https://huggingface.co/qualcomm/Qwen3-ASR-0.6B) | no NPU/Genie figure for IQ-9075; only GeniEX llama.cpp q8\_0, ctx 512: 26.8 / 54.1 / 56.1 tok/s, 3 unlabelled; no encoder or first-token time; not comparable |

#### 1.16 Moonshine-Tiny

**Setup**

- model: Moonshine-Tiny
- variant/precision: quant not published
- runner: asr_cmdline_tool moonshine
- date: 2026-11-25
- setup: quant not published; drives the Neuron runtime directly (3 model files); MTK's test\_audio\_16k.wav (\~4.1 s); MTK publishes transcripts, no timing; wall time only.
- g5100_published: not offered
- runner_detail: prebuilts 873f2dd with its Neuron 8.2.16 runtime; MTK's package command (asr\_cmdline\_tool moonshine, test\_audio\_16k.wav).
- results_file: `team/results/moonshine-tiny.md`

| metric | MB US G720 EVK, v26.0 | unit | mtk_published | MB US G720 EVK, PR2 | pr2_vs_v26.0 | notes |
|---|---|---|---|---|---|---|
| Status | runs; correct transcript |  | "V" (supported, no number) | runs; transcript identical to v26.0 (after stripping the PTY CR byte) |  | Transcript identical to MTK's expected text. |
| End-to-end wall time, 4.09 s clip (process start → exit, includes DLA load) | 199 (198–201) | ms | not published | 283 ms (270–292) | not comparable: v26.0 captured with first harness | The runner prints no per-stage timing, so wall time is the only measure. |
| RTF, process-start-to-exit batch throughput proxy (not streaming latency), wall / input audio | 0.049 (derived) | ratio | not published | 0.069 wall/input audio (derived) | not comparable: v26.0 captured with first harness |  |
| RTF, process-start-to-exit batch throughput proxy (not streaming latency), wall / processed audio (two 2 s chunks; 0.087 s tail skipped) | 0.0498 (derived) | ratio | not published |  |  |  |
| Memory | not reliably measured: the run is shorter than the 0.25 s sampling interval \[UNVERIFIED\] |  | not published | not reliably measured (MemAvailable drop 157 MiB; not comparable: v26.0 captured with first harness) |  |  |
