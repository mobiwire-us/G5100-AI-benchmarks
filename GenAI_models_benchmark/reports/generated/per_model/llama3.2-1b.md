# llama3.2-1b — PR2 明细

- 类别：llm
- Runner：llm_cmdline_tool
- 已知问题：MTK script applies Qwen template to Llama model; literal run is the record; speed change <=1.3%
- Deviation：rerun with --preformatter Llama3NoInput
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 26.005 | 25.8933 | 26.1016 | 24.92 | 4.35 |
| A3 Prompt Mode | 389.4807 | 387.847 | 391.111 | 400.57 | -2.77 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/llama3.2-1b/run0_warmup|run1|run2|run3/`