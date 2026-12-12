# qwen3-8b — PR2 明细

- 类别：llm
- Runner：llm_cmdline_tool
- 已知问题：INT16 act, INT8 KV; 2048c; 2 x 3.8 GB NPU files under 7.6 GB RAM
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 4.804 | 4.7807 | 4.8267 | 4.76 | 0.92 |
| A3 Prompt Mode | 78.2985 | 78.0978 | 78.4466 | 80.17 | -2.33 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/qwen3-8b/run0_warmup|run1|run2|run3/`