# gemma3-1b — PR2 明细

- 类别：llm
- Runner：llm_cmdline_tool
- 已知问题：shipped script rejects GemmaNoInput and hangs on 62 whitespace-only tokenizer entries (n=1 per case); record is deviation run; not like-for-like
- Deviation：Gemma3 template + no --preformatter + tokenizer without 62 whitespace-only entries + -m 250
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 25.766 | 24.8292 | 26.6532 | 26.44 | -2.55 |
| A3 Prompt Mode | 569.8863 | 562.727 | 577.433 | 583.01 | -2.25 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/gemma3-1b/run0_warmup|run1|run2|run3/`