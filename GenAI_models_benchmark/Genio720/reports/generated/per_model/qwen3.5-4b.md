# qwen3.5-4b — PR2 明细

- 类别：vlm
- Runner：mllm_llava（包内自带）
- 已知问题：8 full + 24 linear attention; Prompt Mode excludes vision step; definition mismatch
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 6.8562 | 6.7942 | 6.8916 | 6.87 | -0.2 |
| A3 Prompt Mode | 97.8857 | 97.6731 | 98.0071 | 97.2 | 0.71 |
| A3 Prompt Mode (incl. vision) | 79.382 | 79.253 | 79.4549 | 97.2 |  |
| A4 ViT | 609.6133 | 609.09 | 610.58 | 610 | -0.06 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/qwen3.5-4b/run0_warmup|run1|run2|run3/`