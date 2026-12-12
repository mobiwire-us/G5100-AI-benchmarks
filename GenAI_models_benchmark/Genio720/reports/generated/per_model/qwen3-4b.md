# qwen3-4b — PR2 明细

- 类别：llm
- Runner：llm_cmdline_tool
- 已知问题：shared weights; 2048c; tool-page prefill -6.4%
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 7.2039 | 7.1741 | 7.2246 | 7.25 | -0.64 |
| A3 Prompt Mode | 122.527 | 122.345 | 122.697 | 125.58 | -2.43 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/qwen3-4b/run0_warmup|run1|run2|run3/`