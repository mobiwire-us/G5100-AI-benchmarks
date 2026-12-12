# G720 EVK Benchmark 复现报告 — PR2 单镜像

> 项目：MediaTek Genio 720 EVK，rity v26.1-pr2（内核 6.6.152）
> 轮次：每模型 1 轮预热（不计均值）+ 3 轮正式测试（mean / min–max）
> 对照：MTK AI Hub 发布值（delta_pct）；**本报告不含 pr2_vs_v26.0 列**（仅单镜像）

## 1. 总览

| 项目 | 值 |
|---|---|
| 可运行模型 | 15 |
| 已解析模型 | 15 |
| 超差项（\|delta_pct\| > 5.0%） | 5 |
| 答案一致性异常 | 0 |
| 不可用/缺失资产 | 见 `missing_assets.md` |

## 2. 关键结论

- PR2 单镜像，未做烧录、未做双镜像对比。
- 所有 `[UNVERIFIED]`、`not like-for-like`、冷启动 `n=1` 标记原样保留。
- VLM "Prompt Mode" 存在定义不一致：Qwen3-VL-2B / Gemma4-E2B 含视觉步骤，Qwen3.5-2B 不含；分别列示。

## 3. 跨模型对比

| 模型 | 类别 | Decode (tok/s) | delta_pct | Prompt Mode (tok/s) | 口径 | delta_pct | ViT (ms) | 答案一致 |
|---|---|---:|---:|---:|---:|---:|---:|:---:|
| gemma3-1b | llm | 25.77 | -2.55 | 569.89 | prefill | -2.25 |  | YES |
| gemma3-4b | llm | 5.78 | -2.49 | 171.82 | prefill | -2.81 |  | YES |
| gemma4-e2b | vlm | 11.30 | 5.95 | 130.88 | incl.vision | 2.25 | 1228.28 | YES |
| llama3.2-1b | llm | 26.00 | 4.35 | 389.48 | prefill | -2.77 |  | YES |
| llama3.2-3b | llm | 10.40 | 0.38 | 148.41 | prefill | -3.36 |  | YES |
| moonshine-tiny | asr |  |  |  | prefill |  |  | YES |
| qwen3-0.6b | llm | 21.73 | -5.25 | 505.83 | prefill | -5.62 |  | YES |
| qwen3-1.7b | llm | 13.80 | -0.27 | 258.31 | prefill | -1.68 |  | YES |
| qwen3-4b | llm | 7.20 | -0.64 | 122.53 | prefill | -2.43 |  | YES |
| qwen3-8b | llm | 4.80 | 0.92 | 78.30 | prefill | -2.33 |  | YES |
| qwen3-asr-0.6b | asr | 7.70 | 8.46 | 128.64 | prefill | 0.82 |  | YES |
| qwen3.5-2b | vlm | 9.27 | 0.09 | 252.43 | prefill | 0.65 | 611.11 | YES |
| qwen3.5-4b | vlm | 6.86 | -0.20 | 97.89 | prefill | 0.71 | 609.61 | YES |
| qwen3vl-2b | vlm | 14.69 | 1.81 | 203.97 | incl.vision | 2.11 | 496.25 | YES |
| whisper-base-8w16a | asr | 173.51 | -0.74 |  | prefill |  |  | YES |


## 4. 超差项（> ±5.0%）

- **gemma4-e2b / decode_tps**: 11.3047 vs MTK 10.67 → 5.95%，cause pending
- **qwen3-0.6b / decode_tps**: 21.7253 vs MTK 22.93 → -5.25%，[UNVERIFIED]
- **qwen3-0.6b / prompt_tps**: 505.826 vs MTK 535.94 → -5.62%，[UNVERIFIED]
- **qwen3-asr-0.6b / decode_tps**: 7.7006 vs MTK 7.1 → 8.46%，[UNVERIFIED]
- **qwen3vl-2b / vit_ms**: 496.25 vs MTK 430 → 15.41%，[UNVERIFIED]


## 5. `[UNVERIFIED]` / not like-for-like 清单

- **gemma3-1b**: shipped script rejects GemmaNoInput and hangs on 62 whitespace-only tokenizer entries (n=1 per case); record is deviation run; not like-for-like；**not like-for-like**
- **gemma3-4b**: Yocto config DLA filenames do not match package (Overall_128t1024c_0.dla vs shipped); load fails at 0.1 s; record is deviation run; not like-for-like；**not like-for-like**
- **gemma4-e2b**: Prompt Mode includes vision step; definition mismatch
- **llama3.2-1b**: MTK script applies Qwen template to Llama model; literal run is the record; speed change <=1.3%
- **llama3.2-3b**: MTK script applies Qwen template to Llama model; literal run is the record; shipped Yocto YAML stopToken is 128001 only; list [128001,128008,128009] is commented out
- **moonshine-tiny**: wall time only; memory sampling unreliable (run shorter than 0.25 s)
- **qwen3-0.6b**: A3 Prompt Mode -6.4% vs MTK, cause UNVERIFIED
- **qwen3-4b**: shared weights; 2048c; tool-page prefill -6.4%
- **qwen3-8b**: INT16 act, INT8 KV; 2048c; 2 x 3.8 GB NPU files under 7.6 GB RAM
- **qwen3-asr-0.6b**: decode +6.6% vs published, cause UNVERIFIED
- **qwen3.5-2b**: Prompt Mode excludes vision step; definition mismatch
- **qwen3.5-4b**: 8 full + 24 linear attention; Prompt Mode excludes vision step; definition mismatch
- **qwen3vl-2b**: ViT 503.4 vs 430 ms (+17%), cause UNVERIFIED; Prompt Mode definition inconsistent across VLMs; report incl. vision separately
- **whisper-base-8w16a**: PR2 encoder +8.0% vs v26.0 (not applicable in single-image report); MTK publishes no image/runner build; like-for-like UNVERIFIED


## 6. 缺失资产与不可用指标

见 `reports/generated/missing_assets.md`：
- `qwen3-4b.zip` 截断（无中央目录）；
- `qwen3-8b`、`qwen3.5-4b` 本地缺包；
- `qwen3vl-4b` MTK 无 G720 包（skip）；
- Moonshine-Tiny 无 timing 指标，仅 wall time + 转录匹配。

## 7. 待反馈 MTK 的问题

1. Gemma3-1B：62 条纯空白 tokenizer 条目导致 hang（n=1）。
2. Gemma3-4B：Yocto 配置模型文件名与包不匹配导致加载失败。
3. Llama3.2-1B/3B：脚本误用 Qwen 模板；3B stop token 列表被注释。
4. VLM "Prompt Mode" 定义不统一。
5. Qwen3-VL-2B ViT +17%，原因 `[UNVERIFIED]`。