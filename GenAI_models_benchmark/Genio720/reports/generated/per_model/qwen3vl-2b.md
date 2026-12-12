# qwen3vl-2b — PR2 明细

- 类别：vlm
- Runner：mllm_llava
- 已知问题：ViT 503.4 vs 430 ms (+17%), cause UNVERIFIED; Prompt Mode definition inconsistent across VLMs; report incl. vision separately
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 14.6919 | 14.6876 | 14.6964 | 14.43 | 1.81 |
| A3 Prompt Mode | 203.9713 | 202.928 | 205.778 | 199.75 | 2.11 |
| A3 Prompt Mode (prefill only) | 337.368 | 335.028 | 341.669 | 199.75 |  |
| A3 Prompt Mode (incl. vision) | 203.9713 | 202.928 | 205.778 | 199.75 | 2.11 |
| A4 ViT | 496.25 | 494.79 | 497.42 | 430 | 15.41 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/qwen3vl-2b/run0_warmup|run1|run2|run3/`