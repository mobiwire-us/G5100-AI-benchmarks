# gemma3-4b — PR2 明细

- 类别：llm
- Runner：llm_cmdline_tool
- 已知问题：Yocto config DLA filenames do not match package (Overall_128t1024c_0.dla vs shipped); load fails at 0.1 s; record is deviation run; not like-for-like
- Deviation：correct Yocto model-file names + Gemma3 template + no --preformatter + tokenizer without whitespace-only entries + -m 250
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 5.7823 | 5.7412 | 5.8097 | 5.93 | -2.49 |
| A3 Prompt Mode | 171.817 | 170.692 | 172.504 | 176.79 | -2.81 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/gemma3-4b/run0_warmup|run1|run2|run3/`