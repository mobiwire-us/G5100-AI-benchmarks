# llama3.2-3b — PR2 明细

- 类别：llm
- Runner：llm_cmdline_tool
- 已知问题：MTK script applies Qwen template to Llama model; literal run is the record; shipped Yocto YAML stopToken is 128001 only; list [128001,128008,128009] is commented out
- Deviation：rerun with --preformatter Llama3NoInput; Yocto YAML with stopToken [128001,128008,128009] enabled; rerun with both templates
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 10.3992 | 10.3804 | 10.4121 | 10.36 | 0.38 |
| A3 Prompt Mode | 148.4073 | 148.141 | 148.741 | 153.56 | -3.36 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/llama3.2-3b/run0_warmup|run1|run2|run3/`