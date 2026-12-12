# qwen3-0.6b — PR2 明细

- 类别：llm
- Runner：llm_cmdline_tool
- 已知问题：A3 Prompt Mode -6.4% vs MTK, cause UNVERIFIED
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 21.7253 | 20.2991 | 22.4933 | 22.93 | -5.25 |
| A3 Prompt Mode | 505.826 | 499.457 | 509.494 | 535.94 | -5.62 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/qwen3-0.6b/run0_warmup|run1|run2|run3/`