# gemma4-e2b — PR2 明细

- 类别：vlm
- Runner：mllm_llava（包内自带）
- 已知问题：Prompt Mode includes vision step; definition mismatch
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 11.3047 | 11.2949 | 11.3144 | 10.67 | 5.95 |
| A3 Prompt Mode | 130.8783 | 130.611 | 131.071 | 128.0 | 2.25 |
| A3 Prompt Mode (prefill only) | 225.1217 | 224.648 | 225.462 | 128.0 |  |
| A3 Prompt Mode (incl. vision) | 130.8783 | 130.611 | 131.071 | 128.0 | 2.25 |
| A4 ViT | 1228.28 | 1226.54 | 1230.69 | 1250 | -1.74 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/gemma4-e2b/run0_warmup|run1|run2|run3/`