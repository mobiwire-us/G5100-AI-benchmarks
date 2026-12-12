# qwen3-asr-0.6b — PR2 明细

- 类别：asr
- Runner：asr_cmdline_tool
- 已知问题：decode +6.6% vs published, cause UNVERIFIED
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 7.7006 | 7.6954 | 7.7085 | 7.1 | 8.46 |
| A3 Prompt Mode | 128.6413 | 128.565 | 128.778 | 127.6 | 0.82 |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/qwen3-asr-0.6b/run0_warmup|run1|run2|run3/`