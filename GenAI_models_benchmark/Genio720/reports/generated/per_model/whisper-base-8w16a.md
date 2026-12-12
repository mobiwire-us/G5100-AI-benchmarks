# whisper-base-8w16a — PR2 明细

- 类别：asr
- Runner：asr_cmdline_tool
- 已知问题：PR2 encoder +8.0% vs v26.0 (not applicable in single-image report); MTK publishes no image/runner build; like-for-like UNVERIFIED
- Deviation：无
- not like-for-like：NO

## 指标（3 轮正式测试）

| 指标 | mean | min | max | MTK 发布值 | delta_pct |
|---|---:|---:|---:|---:|---:|
| A1 Decode | 173.5057 | 173.215 | 173.719 | 174.8 | -0.74 |
| B1 Audio encoder | 177.482 | 177.339 | 177.621 |  |  |


## 答案一致性

一致

## 原始日志

`data/raw/pr2/whisper-base-8w16a/run0_warmup|run1|run2|run3/`