# 文档总结：MTK G720 EVK benchmarking - Part 1

该文档是 MobiWire 团队在 **MediaTek G720 EVK** 上复现 MediaTek AI Hub 已发布模型 benchmark 的测试报告（Part 1）。核心目标是：用 MTK 官方模型包和命令脚本，验证公布的性能数据是否可复现，并对比 `rity v26.0`（内核 6.6.137）与 `rity v26.1-pr2`（内核 6.6.152）两个镜像。所有测试均为 3 次运行取均值（附最小–最大值），每次检查输出一致性；Neuron runtime 8.2.16、runner 二进制、模型包在两次镜像中均完全相同。

## 1. 测试的模型（共 15 个实际跑通，另 1 个未测）

| 类别 | 模型 |
|---|---|
| LLM（8 个） | Qwen3-0.6B、Qwen3-1.7B、Qwen3-4B、Qwen3-8B；gemma3-1B / gemma3-4B（纯文本，原版脚本失败，用修正后的 deviation 运行）；llama3.2-1B-Instruct、llama3.2-3B-Instruct |
| VLM（4 个跑通） | Qwen3-VL-2B、Gemma4-E2B、Qwen3.5-2B、Qwen3.5-4B |
| VLM（未测） | Qwen3-VL-4B：MTK 无 G720 包，G5100 包在 G720 上加载失败 |
| ASR（3 个） | Whisper-base（8w16a）、Qwen3-ASR-0.6B、Moonshine-Tiny |

## 2. 主要测试 Metrics

- **解码/预填充性能**：A1 Decode（tok/s，含 record / 逐 prompt 均值 / 工具页复现）；A2 Prefill real tokens（tok/s）；A3 Prefill Prompt Mode（tok/s，VLM 另区分是否包含视觉步骤）；A4 ViT/图像编码耗时（ms，仅 VLM）。
- **延迟**：A5 runner 上报 TTFT、A6 墙钟 TTFT（逐 prompt / 进程启动后热启动 / 冷启动，ms）；A7 每条回答平均端到端耗时（s）；A8 初始化耗时与 Prefill→Decode 切换耗时（s）。
- **资源占用**：A9 CPU 均值/峰值（%）、A10 GPU（%）、A11 NPU busy 代理指标（%）、A12 MemAvailable 下降量与 runner 峰值 RSS（MiB）、A13 模型包大小（MB）、A16 SoC 温度均值/最大值（°C）。
- **正确性/输出**：A17 输出文本伪影（如 SentencePiece `▁▁` 标记）、VLM 描述是否符合 MTK 判定标准、ASR 转录与预期文本逐词匹配、B3 词错误率 WER。
- **ASR 专有**：音频编码器耗时（B1）、实时率 RTF（B2）、端到端墙钟时间、TTFT（编码器+强制前缀）。
- 所有指标均同时给出 `mtk_published` 对照值、`delta_pct`（相对 MTK 的偏差）和 `pr2_vs_v26.0`（两镜像差异）。

## 3. 关键结论

- **镜像对比**：v26.0 与 PR2 结果高度接近，PR2 绝大多数指标略慢 0.3–3%。
- **复现度**：12 个可运行 LLM/VLM 中，10 个的 Decode 在 ±5% 内复现 MTK 数据；Gemma3-1B/4B 需小幅修正后才能跑通并复现（非严格等价对比）。
- **超差项**：Qwen3-VL-2B 的 ViT 503.4 vs 430 ms（+17%，原因未证实）；Qwen3-0.6B Prompt Mode −6.4%；Qwen3-4B 工具页 prefill −6.4%。
- **ASR**：3 个模型全部通过；Qwen3-ASR-0.6B Decode 7.57 vs 7.1 tok/s（+6.6%，疑似新版 runner 所致）；Whisper-base 三次均值在 ±5% 内，但 PR2 编码器慢 8%。
- **待反馈 MTK 的问题**：Gemma3-1B 因 62 条纯空白 tokenizer 条目挂死；Gemma3-4B 的 Yocto 配置模型文件名不匹配导致加载失败；Llama3.2-3B 仅识别停止 token 128001，且两个 Llama 脚本误用 Qwen 模板；VLM 的 "Prompt Mode" 定义不统一（有的含视觉步骤，有的不含）。
- **跨厂商对比**：Qualcomm IQ9 和 NVIDIA Jetson 公布的 Decode 数据均高于 G720，但非同条件对比，文档建议待 G5100 板卡到手后再做对等比较。
