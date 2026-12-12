# qwen3.5-2b — PR2 明细

- 类别：vlm
- Runner：mllm_llava（包内自带）
- 已知问题：Prompt Mode excludes vision step; definition mismatch
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 9.2684 | 9.1921 | 9.3168 | 9.26 | 0.09 |
| A3 Prompt Mode | 252.4253 | 252.385 | 252.487 | 250.8 | 0.65 |
| A3 Prompt Mode (incl. vision) | 157.5123 | 157.5 | 157.533 | 250.8 |  |
| A4 ViT | 611.1067 | 611.03 | 611.15 | 610 | 0.18 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/qwen3.5-2b/run0_warmup|run1|run2|run3/`