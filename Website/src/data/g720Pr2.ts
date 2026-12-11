export interface Pr2Source {
  source: string
  image: string
  kernel: string
  note: string
}

export interface Pr2Overview {
  model: string
  category: string
  decode: string
  decodeDelta: string
  prompt: string
  promptMode: string
  promptDelta: string
  vit: string
  consistent: string
}

export interface Pr2Metric {
  metric: string
  current: string
  range: string
  yiouPr2: string
  vsYiou: string
  mtk: string
  vsMtk: string
}

export interface Pr2ReferenceMetric {
  label: string
  value: string
}

export interface Pr2ModelDetail {
  model: string
  category: string
  status: string
  runner: string
  maxTokens: string
  preformatter: string
  mtkPromptMode: string
  deviation: string
  consistency: string
  knownIssue: string
  metrics: Pr2Metric[]
  referenceMetrics: Pr2ReferenceMetric[]
}

export interface Pr2DeviationRun {
  variant: string
  exitCode: string
  wallClock: string
  answers: string
}

export interface Pr2Deviation {
  model: string
  problem: string
  solution: string
  comparability: string
  runs: Pr2DeviationRun[]
}

export const g720Pr2Sources: Pr2Source[] = [
  {
    "source": "MTK 发布值",
    "image": "rity v26.0（Yocto 26.0）",
    "kernel": "6.6.137",
    "note": "MTK AI Hub 公开 benchmark 数据，基于 v26.0 镜像"
  },
  {
    "source": "YIOU PR2",
    "image": "rity v26.1-pr2",
    "kernel": "6.6.152",
    "note": "MobiWire/YIOU 团队在 PR2 镜像上的实测（genio720-part1-benchmarks.md PR2 列）"
  },
  {
    "source": "本次实测",
    "image": "rity v26.1-pr2",
    "kernel": "6.6.152",
    "note": "本次在 PR2 镜像上的实测（性能模式，1 预热 + 3 正式轮均值/min-max）"
  }
]

export const g720Pr2Notes: string[] = [
  "重要：MTK 发布数据基于 Yocto v26.0（内核 6.6.137），而 PR2 是 v26.1-pr2（内核 6.6.152）。",
  "本次实测与 YIOU PR2 同为 PR2 镜像，可直接比较；与 MTK 发布值的 delta_pct 包含镜像版本差异与复现差异，需结合 YIOU PR2 对照判断。",
  "VLM Prompt Mode 存在口径差异：gemma4-e2b/qwen3vl-2b 的 MTK 值含视觉步骤（incl. vision），qwen3.5-2b/4b 不含。"
]

export const g720Pr2Overview: Pr2Overview[] = [
  {
    "model": "gemma3-1b",
    "category": "llm",
    "decode": "25.77",
    "decodeDelta": "-2.55",
    "prompt": "569.89",
    "promptMode": "prefill",
    "promptDelta": "-2.25",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "gemma3-4b",
    "category": "llm",
    "decode": "5.78",
    "decodeDelta": "-2.49",
    "prompt": "171.82",
    "promptMode": "prefill",
    "promptDelta": "-2.81",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "gemma4-e2b",
    "category": "vlm",
    "decode": "11.30",
    "decodeDelta": "5.95",
    "prompt": "130.88",
    "promptMode": "incl.vision",
    "promptDelta": "2.25",
    "vit": "1228.28",
    "consistent": "YES"
  },
  {
    "model": "llama3.2-1b",
    "category": "llm",
    "decode": "26.00",
    "decodeDelta": "4.35",
    "prompt": "389.48",
    "promptMode": "prefill",
    "promptDelta": "-2.77",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "llama3.2-3b",
    "category": "llm",
    "decode": "10.40",
    "decodeDelta": "0.38",
    "prompt": "148.41",
    "promptMode": "prefill",
    "promptDelta": "-3.36",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "moonshine-tiny",
    "category": "asr",
    "decode": "—",
    "decodeDelta": "—",
    "prompt": "—",
    "promptMode": "prefill",
    "promptDelta": "—",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "qwen3-0.6b",
    "category": "llm",
    "decode": "21.73",
    "decodeDelta": "-5.25",
    "prompt": "505.83",
    "promptMode": "prefill",
    "promptDelta": "-5.62",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "qwen3-1.7b",
    "category": "llm",
    "decode": "13.80",
    "decodeDelta": "-0.27",
    "prompt": "258.31",
    "promptMode": "prefill",
    "promptDelta": "-1.68",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "qwen3-4b",
    "category": "llm",
    "decode": "7.20",
    "decodeDelta": "-0.64",
    "prompt": "122.53",
    "promptMode": "prefill",
    "promptDelta": "-2.43",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "qwen3-8b",
    "category": "llm",
    "decode": "4.80",
    "decodeDelta": "0.92",
    "prompt": "78.30",
    "promptMode": "prefill",
    "promptDelta": "-2.33",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "qwen3-asr-0.6b",
    "category": "asr",
    "decode": "7.70",
    "decodeDelta": "8.46",
    "prompt": "128.64",
    "promptMode": "prefill",
    "promptDelta": "0.82",
    "vit": "—",
    "consistent": "YES"
  },
  {
    "model": "qwen3.5-2b",
    "category": "vlm",
    "decode": "9.27",
    "decodeDelta": "0.09",
    "prompt": "252.43",
    "promptMode": "prefill",
    "promptDelta": "0.65",
    "vit": "611.11",
    "consistent": "YES"
  },
  {
    "model": "qwen3.5-4b",
    "category": "vlm",
    "decode": "6.86",
    "decodeDelta": "-0.20",
    "prompt": "97.89",
    "promptMode": "prefill",
    "promptDelta": "0.71",
    "vit": "609.61",
    "consistent": "YES"
  },
  {
    "model": "qwen3vl-2b",
    "category": "vlm",
    "decode": "14.69",
    "decodeDelta": "1.81",
    "prompt": "203.97",
    "promptMode": "incl.vision",
    "promptDelta": "2.11",
    "vit": "496.25",
    "consistent": "YES"
  },
  {
    "model": "whisper-base-8w16a",
    "category": "asr",
    "decode": "173.51",
    "decodeDelta": "-0.74",
    "prompt": "—",
    "promptMode": "prefill",
    "promptDelta": "—",
    "vit": "—",
    "consistent": "YES"
  }
]

export const g720Pr2Details: Pr2ModelDetail[] = [
  {
    "model": "gemma3-1b",
    "category": "llm",
    "status": "runnable",
    "runner": "llm_cmdline_tool",
    "maxTokens": "250",
    "preformatter": "无",
    "mtkPromptMode": "",
    "deviation": "Gemma3 template + no --preformatter + tokenizer without 62 whitespace-only entries + -m 250",
    "consistency": "YES",
    "knownIssue": "shipped script rejects GemmaNoInput and hangs on 62 whitespace-only tokenizer entries (n=1 per case); record is deviation run; not like-for-like",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "25.77",
        "range": "24.83–26.65 (3)",
        "yiouPr2": "25.47",
        "vsYiou": "+1.16%",
        "mtk": "26.44",
        "vsMtk": "-2.55%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "569.89",
        "range": "562.73–577.43 (3)",
        "yiouPr2": "553.74",
        "vsYiou": "+2.92%",
        "mtk": "583.01",
        "vsMtk": "-2.25%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "231.72",
        "range": "231.32–231.93 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "0.38",
        "range": "0.38–0.39 (3)",
        "yiouPr2": "0.36",
        "vsYiou": "+5.47%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.24",
        "range": "0.23–0.25 (3)",
        "yiouPr2": "0.23",
        "vsYiou": "+3.04%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "105.27",
        "range": "101.90–108.77 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode, MTK script as shipped",
        "value": "26.00"
      },
      {
        "label": "A1 Decode, deviation (record; not like-for-like)",
        "value": "25.47"
      },
      {
        "label": "A1 Decode, deviation, prompt-level mean",
        "value": "25.51"
      },
      {
        "label": "A1 Decode, deviation, tool-page run",
        "value": "25.88"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "102.80"
      },
      {
        "label": "A3 Prefill, MTK script as shipped",
        "value": "26.00"
      },
      {
        "label": "A3 Prefill, Prompt Mode, deviation (record; not like-for-like)",
        "value": "553.74"
      },
      {
        "label": "A3 Prefill, Prompt Mode, deviation, tool-page run",
        "value": "565.72"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "233.80"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "474.70"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "1032.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "1724.00"
      }
    ]
  },
  {
    "model": "gemma3-4b",
    "category": "llm",
    "status": "runnable",
    "runner": "llm_cmdline_tool",
    "maxTokens": "250",
    "preformatter": "无",
    "mtkPromptMode": "",
    "deviation": "correct Yocto model-file names + Gemma3 template + no --preformatter + tokenizer without whitespace-only entries + -m 250",
    "consistency": "YES",
    "knownIssue": "Yocto config DLA filenames do not match package (Overall_128t1024c_0.dla vs shipped); load fails at 0.1 s; record is deviation run; not like-for-like",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "5.78",
        "range": "5.74–5.81 (3)",
        "yiouPr2": "5.78",
        "vsYiou": "+0.04%",
        "mtk": "5.93",
        "vsMtk": "-2.49%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "171.82",
        "range": "170.69–172.50 (3)",
        "yiouPr2": "174.74",
        "vsYiou": "-1.67%",
        "mtk": "176.79",
        "vsMtk": "-2.81%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "739.42",
        "range": "737.51–742.13 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "1.02",
        "range": "1.00–1.04 (3)",
        "yiouPr2": "0.92",
        "vsYiou": "+11.16%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "1.74",
        "range": "1.70–1.77 (3)",
        "yiouPr2": "0.79",
        "vsYiou": "+120.13%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "474.76",
        "range": "472.55–478.07 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode, MTK script as shipped",
        "value": "26.00"
      },
      {
        "label": "A1 Decode, deviation (record; not like-for-like)",
        "value": "5.78"
      },
      {
        "label": "A1 Decode, deviation, prompt-level mean",
        "value": "5.79"
      },
      {
        "label": "A1 Decode, deviation, tool-page run",
        "value": "5.79"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "32.50"
      },
      {
        "label": "A3 Prefill, MTK script as shipped",
        "value": "26.00"
      },
      {
        "label": "A3 Prefill, Prompt Mode, deviation (record; not like-for-like)",
        "value": "174.74"
      },
      {
        "label": "A3 Prefill, Prompt Mode, deviation, tool-page run",
        "value": "176.46"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "735.10"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "1528.00"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "2648.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "4457.00"
      }
    ]
  },
  {
    "model": "gemma4-e2b",
    "category": "vlm",
    "status": "runnable",
    "runner": "mllm_llava",
    "maxTokens": "512",
    "preformatter": "Gemma4NoInput",
    "mtkPromptMode": "incl_vision",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "Prompt Mode includes vision step; definition mismatch",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "11.30",
        "range": "11.29–11.31 (3)",
        "yiouPr2": "10.89",
        "vsYiou": "+3.81%",
        "mtk": "10.67",
        "vsMtk": "+5.95%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "225.12",
        "range": "224.65–225.46 (3)",
        "yiouPr2": "221.16",
        "vsYiou": "+1.79%",
        "mtk": "128.00",
        "vsMtk": "+75.88%"
      },
      {
        "metric": "A3 incl. vision (tok/s)",
        "current": "130.88",
        "range": "130.61–131.07 (3)",
        "yiouPr2": "128.16",
        "vsYiou": "+2.12%",
        "mtk": "—",
        "vsMtk": "+2.25%"
      },
      {
        "metric": "A4 ViT (ms)",
        "current": "1228.28",
        "range": "1226.54–1230.69 (3)",
        "yiouPr2": "1259.90",
        "vsYiou": "-2.51%",
        "mtk": "1250.00",
        "vsMtk": "-1.74%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "2934.76",
        "range": "2930.42–2940.80 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "0.58",
        "range": "0.56–0.61 (3)",
        "yiouPr2": "0.57",
        "vsYiou": "+2.33%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.04",
        "range": "0.04–0.04 (3)",
        "yiouPr2": "0.03",
        "vsYiou": "+13.51%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "24.14",
        "range": "24.13–24.14 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "10.89"
      },
      {
        "label": "A1 Decode, cold (n = 1)",
        "value": "10.76"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "166.40"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "221.16"
      },
      {
        "label": "A3 Prefill, incl. vision",
        "value": "128.16"
      },
      {
        "label": "A4 ViT / image encode",
        "value": "1259.90"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "2997.10"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "3032.00"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "3758.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "4261.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.03"
      }
    ]
  },
  {
    "model": "llama3.2-1b",
    "category": "llm",
    "status": "runnable",
    "runner": "llm_cmdline_tool",
    "maxTokens": "512",
    "preformatter": "QwenNoInput",
    "mtkPromptMode": "",
    "deviation": "rerun with --preformatter Llama3NoInput",
    "consistency": "YES",
    "knownIssue": "MTK script applies Qwen template to Llama model; literal run is the record; speed change <=1.3%",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "26.00",
        "range": "25.89–26.10 (3)",
        "yiouPr2": "25.62",
        "vsYiou": "+1.50%",
        "mtk": "24.92",
        "vsMtk": "+4.35%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "389.48",
        "range": "387.85–391.11 (3)",
        "yiouPr2": "383.21",
        "vsYiou": "+1.64%",
        "mtk": "400.57",
        "vsMtk": "-2.77%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "344.59",
        "range": "344.06–345.11 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "0.53",
        "range": "0.52–0.53 (3)",
        "yiouPr2": "0.53",
        "vsYiou": "-0.30%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.28",
        "range": "0.28–0.29 (3)",
        "yiouPr2": "0.29",
        "vsYiou": "-2.00%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "178.96",
        "range": "178.36–179.67 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "25.62"
      },
      {
        "label": "A1 Decode, prompt-level mean",
        "value": "25.69"
      },
      {
        "label": "A1 Decode, Llama3NoInput deviation",
        "value": "25.55"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "166.40"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "383.21"
      },
      {
        "label": "A3 Prefill, Prompt Mode, Llama3NoInput deviation",
        "value": "380.29"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "336.30"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "624.80"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "1336.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "2003.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.29"
      }
    ]
  },
  {
    "model": "llama3.2-3b",
    "category": "llm",
    "status": "runnable",
    "runner": "llm_cmdline_tool",
    "maxTokens": "512",
    "preformatter": "QwenNoInput",
    "mtkPromptMode": "",
    "deviation": "rerun with --preformatter Llama3NoInput; Yocto YAML with stopToken [128001,128008,128009] enabled; rerun with both templates",
    "consistency": "YES",
    "knownIssue": "MTK script applies Qwen template to Llama model; literal run is the record; shipped Yocto YAML stopToken is 128001 only; list [128001,128008,128009] is commented out",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "10.40",
        "range": "10.38–10.41 (3)",
        "yiouPr2": "10.45",
        "vsYiou": "-0.49%",
        "mtk": "10.36",
        "vsMtk": "+0.38%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "148.41",
        "range": "148.14–148.74 (3)",
        "yiouPr2": "147.93",
        "vsYiou": "+0.32%",
        "mtk": "153.56",
        "vsMtk": "-3.36%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "875.48",
        "range": "874.45–877.39 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "1.25",
        "range": "1.23–1.26 (3)",
        "yiouPr2": "1.24",
        "vsYiou": "+0.75%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "1.58",
        "range": "1.46–1.65 (3)",
        "yiouPr2": "0.75",
        "vsYiou": "+111.51%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "536.38",
        "range": "534.86–537.92 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "10.45"
      },
      {
        "label": "A1 Decode, prompt-level mean",
        "value": "10.45"
      },
      {
        "label": "A1 Decode, Llama3NoInput deviation",
        "value": "10.43"
      },
      {
        "label": "A1 Decode, tool-page run",
        "value": "10.44"
      },
      {
        "label": "A1 Decode, tool-page, Llama3NoInput deviation",
        "value": "10.36"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "64.30"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "147.93"
      },
      {
        "label": "A3 Prefill, Prompt Mode, Llama3NoInput deviation",
        "value": "148.55"
      },
      {
        "label": "A3 Prefill, Prompt Mode, tool-page run",
        "value": "148.71"
      },
      {
        "label": "A3 Prefill, Prompt Mode, tool-page, Llama3NoInput deviation",
        "value": "148.25"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "867.50"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "1614.00"
      }
    ]
  },
  {
    "model": "moonshine-tiny",
    "category": "asr",
    "status": "runnable",
    "runner": "asr_cmdline_tool",
    "maxTokens": "—",
    "preformatter": "无",
    "mtkPromptMode": "",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "wall time only; memory sampling unreliable (run shorter than 0.25 s)",
    "metrics": [
      {
        "metric": "wall_sec (s)",
        "current": "0.25",
        "range": "0.25–0.25 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "RTF, process-start-to-exit batch throughput proxy (not streaming latency), wall / input audio",
        "value": "0.07"
      }
    ]
  },
  {
    "model": "qwen3-0.6b",
    "category": "llm",
    "status": "runnable",
    "runner": "llm_cmdline_tool",
    "maxTokens": "500",
    "preformatter": "Qwen3NoInput",
    "mtkPromptMode": "",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "A3 Prompt Mode -6.4% vs MTK, cause UNVERIFIED",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "21.73",
        "range": "20.30–22.49 (3)",
        "yiouPr2": "21.60",
        "vsYiou": "+0.58%",
        "mtk": "22.93",
        "vsMtk": "-5.25%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "505.83",
        "range": "499.46–509.49 (3)",
        "yiouPr2": "497.06",
        "vsYiou": "+1.76%",
        "mtk": "535.94",
        "vsMtk": "-5.62%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "255.71",
        "range": "255.44–256.00 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "0.26",
        "range": "0.25–0.27 (3)",
        "yiouPr2": "0.27",
        "vsYiou": "-5.19%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.15",
        "range": "0.14–0.17 (3)",
        "yiouPr2": "0.16",
        "vsYiou": "-6.63%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "218.23",
        "range": "208.25–237.46 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "21.60"
      },
      {
        "label": "A1 Decode, prompt-level mean",
        "value": "21.61"
      },
      {
        "label": "A1 Decode, tool-page run",
        "value": "22.04"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "95.10"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "497.06"
      },
      {
        "label": "A3 Prefill, Prompt Mode, tool-page run",
        "value": "506.22"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "258.90"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "424.40"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "881.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "1375.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.16"
      }
    ]
  },
  {
    "model": "qwen3-1.7b",
    "category": "llm",
    "status": "runnable",
    "runner": "llm_cmdline_tool",
    "maxTokens": "384",
    "preformatter": "Qwen3NoInput",
    "mtkPromptMode": "",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "13.80",
        "range": "13.76–13.84 (3)",
        "yiouPr2": "13.56",
        "vsYiou": "+1.79%",
        "mtk": "13.84",
        "vsMtk": "-0.27%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "258.31",
        "range": "258.08–258.65 (3)",
        "yiouPr2": "250.79",
        "vsYiou": "+3.00%",
        "mtk": "262.73",
        "vsMtk": "-1.68%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "496.88",
        "range": "493.75–499.15 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "0.55",
        "range": "0.54–0.56 (3)",
        "yiouPr2": "0.57",
        "vsYiou": "-3.23%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.38",
        "range": "0.37–0.38 (3)",
        "yiouPr2": "0.39",
        "vsYiou": "-3.41%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "291.85",
        "range": "291.09–292.79 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "13.56"
      },
      {
        "label": "A1 Decode, prompt-level mean",
        "value": "13.57"
      },
      {
        "label": "A1 Decode, tool-page run",
        "value": "13.30"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "48.00"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "250.79"
      },
      {
        "label": "A3 Prefill, Prompt Mode, tool-page run",
        "value": "248.51"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "511.40"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "897.80"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "1652.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "2732.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.39"
      }
    ]
  },
  {
    "model": "qwen3-4b",
    "category": "llm",
    "status": "runnable",
    "runner": "llm_cmdline_tool",
    "maxTokens": "384",
    "preformatter": "Qwen3NoInput",
    "mtkPromptMode": "",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "shared weights; 2048c; tool-page prefill -6.4%",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "7.20",
        "range": "7.17–7.22 (3)",
        "yiouPr2": "7.08",
        "vsYiou": "+1.75%",
        "mtk": "7.25",
        "vsMtk": "-0.64%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "122.53",
        "range": "122.34–122.70 (3)",
        "yiouPr2": "120.86",
        "vsYiou": "+1.38%",
        "mtk": "125.58",
        "vsMtk": "-2.43%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "1082.07",
        "range": "1079.13–1084.91 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "0.91",
        "range": "0.87–0.99 (3)",
        "yiouPr2": "1.12",
        "vsYiou": "-18.69%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.04",
        "range": "0.04–0.04 (3)",
        "yiouPr2": "0.01",
        "vsYiou": "+648.21%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "532.76",
        "range": "531.23–534.82 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "7.08"
      },
      {
        "label": "A1 Decode, prompt-level mean",
        "value": "7.08"
      },
      {
        "label": "A1 Decode, tool-page run",
        "value": "7.09"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "23.20"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "120.86"
      },
      {
        "label": "A3 Prefill, Prompt Mode, tool-page run",
        "value": "117.75"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "1060.00"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "1074.00"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "2456.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "2870.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.01"
      }
    ]
  },
  {
    "model": "qwen3-8b",
    "category": "llm",
    "status": "runnable",
    "runner": "llm_cmdline_tool",
    "maxTokens": "384",
    "preformatter": "Qwen3NoInput",
    "mtkPromptMode": "",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "INT16 act, INT8 KV; 2048c; 2 x 3.8 GB NPU files under 7.6 GB RAM",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "4.80",
        "range": "4.78–4.83 (3)",
        "yiouPr2": "4.72",
        "vsYiou": "+1.78%",
        "mtk": "4.76",
        "vsMtk": "+0.92%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "78.30",
        "range": "78.10–78.45 (3)",
        "yiouPr2": "76.41",
        "vsYiou": "+2.47%",
        "mtk": "80.17",
        "vsMtk": "-2.33%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "1630.85",
        "range": "1622.44–1639.52 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "3.16",
        "range": "3.11–3.19 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "3.09",
        "range": "3.06–3.15 (3)",
        "yiouPr2": "3.16",
        "vsYiou": "-2.08%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "878.50",
        "range": "876.37–881.15 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "4.72"
      },
      {
        "label": "A1 Decode, prompt-level mean",
        "value": "4.72"
      },
      {
        "label": "A1 Decode, tool-page run",
        "value": "4.77"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "14.60"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "76.41"
      },
      {
        "label": "A3 Prefill, Prompt Mode, tool-page run",
        "value": "77.26"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "1677.00"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "4833.00"
      },
      {
        "label": "A6 TTFT, from process start, after a previous run",
        "value": "8347.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "8486.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "3.16"
      }
    ]
  },
  {
    "model": "qwen3-asr-0.6b",
    "category": "asr",
    "status": "runnable",
    "runner": "asr_cmdline_tool",
    "maxTokens": "200",
    "preformatter": "无",
    "mtkPromptMode": "",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "decode +6.6% vs published, cause UNVERIFIED",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "7.70",
        "range": "7.70–7.71 (3)",
        "yiouPr2": "7.45",
        "vsYiou": "+3.36%",
        "mtk": "7.10",
        "vsMtk": "+8.46%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "128.64",
        "range": "128.56–128.78 (3)",
        "yiouPr2": "124.85",
        "vsYiou": "+3.04%",
        "mtk": "127.60",
        "vsMtk": "+0.82%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "1145.85",
        "range": "1141.47–1151.88 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "5.74",
        "range": "5.69–5.78 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "7.45"
      },
      {
        "label": "A1 Decode, cold (n = 1)",
        "value": "7.25"
      },
      {
        "label": "A3 Prefill, Prompt Mode incl. audio encoder (record)",
        "value": "124.85"
      },
      {
        "label": "A3 Prefill, Prompt Mode, cold (n = 1)",
        "value": "124.96"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "1160.90"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "1743.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "2022.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.03"
      }
    ]
  },
  {
    "model": "qwen3.5-2b",
    "category": "vlm",
    "status": "runnable",
    "runner": "mllm_llava",
    "maxTokens": "512",
    "preformatter": "Qwen3NoInputNoThink",
    "mtkPromptMode": "prefill_only",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "Prompt Mode excludes vision step; definition mismatch",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "9.27",
        "range": "9.19–9.32 (3)",
        "yiouPr2": "9.17",
        "vsYiou": "+1.07%",
        "mtk": "9.26",
        "vsMtk": "+0.09%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "252.43",
        "range": "252.38–252.49 (3)",
        "yiouPr2": "250.63",
        "vsYiou": "+0.72%",
        "mtk": "250.80",
        "vsMtk": "+0.65%"
      },
      {
        "metric": "A3 incl. vision (tok/s)",
        "current": "157.51",
        "range": "157.50–157.53 (3)",
        "yiouPr2": "156.90",
        "vsYiou": "+0.39%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A4 ViT (ms)",
        "current": "611.11",
        "range": "611.03–611.15 (3)",
        "yiouPr2": "610.30",
        "vsYiou": "+0.13%",
        "mtk": "610.00",
        "vsMtk": "+0.18%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "1631.58",
        "range": "1630.58–1632.55 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "0.79",
        "range": "0.76–0.84 (3)",
        "yiouPr2": "0.85",
        "vsYiou": "-7.22%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.05",
        "range": "0.05–0.05 (3)",
        "yiouPr2": "0.04",
        "vsYiou": "+22.36%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "36.13",
        "range": "36.00–36.38 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "9.17"
      },
      {
        "label": "A1 Decode, cold (n = 1)",
        "value": "8.96"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "157.60"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "250.63"
      },
      {
        "label": "A3 Prefill, incl. vision",
        "value": "156.90"
      },
      {
        "label": "A4 ViT / image encode",
        "value": "610.30"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "1636.40"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "1677.00"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "2829.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "3681.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.04"
      }
    ]
  },
  {
    "model": "qwen3.5-4b",
    "category": "vlm",
    "status": "runnable",
    "runner": "mllm_llava",
    "maxTokens": "512",
    "preformatter": "Qwen3NoInputNoThink",
    "mtkPromptMode": "prefill_only",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "8 full + 24 linear attention; Prompt Mode excludes vision step; definition mismatch",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "6.86",
        "range": "6.79–6.89 (3)",
        "yiouPr2": "6.74",
        "vsYiou": "+1.72%",
        "mtk": "6.87",
        "vsMtk": "-0.20%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "97.89",
        "range": "97.67–98.01 (3)",
        "yiouPr2": "96.66",
        "vsYiou": "+1.27%",
        "mtk": "97.20",
        "vsMtk": "+0.71%"
      },
      {
        "metric": "A3 incl. vision (tok/s)",
        "current": "79.38",
        "range": "79.25–79.45 (3)",
        "yiouPr2": "78.40",
        "vsYiou": "+1.25%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A4 ViT (ms)",
        "current": "609.61",
        "range": "609.09–610.58 (3)",
        "yiouPr2": "615.20",
        "vsYiou": "-0.91%",
        "mtk": "610.00",
        "vsMtk": "-0.06%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "3230.65",
        "range": "3227.06–3236.72 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "1.06",
        "range": "0.88–1.26 (3)",
        "yiouPr2": "1.01",
        "vsYiou": "+5.00%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.08",
        "range": "0.08–0.08 (3)",
        "yiouPr2": "0.07",
        "vsYiou": "+10.35%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "56.12",
        "range": "55.72–56.58 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "6.74"
      },
      {
        "label": "A1 Decode, cold (n = 1)",
        "value": "6.72"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "60.80"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "96.66"
      },
      {
        "label": "A3 Prefill, incl. vision",
        "value": "78.40"
      },
      {
        "label": "A4 ViT / image encode",
        "value": "615.20"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "3268.20"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "3343.00"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "4660.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "5516.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.07"
      }
    ]
  },
  {
    "model": "qwen3vl-2b",
    "category": "vlm",
    "status": "runnable",
    "runner": "mllm_llava",
    "maxTokens": "128",
    "preformatter": "Qwen3VLNoInput",
    "mtkPromptMode": "incl_vision",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "ViT 503.4 vs 430 ms (+17%), cause UNVERIFIED; Prompt Mode definition inconsistent across VLMs; report incl. vision separately",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "14.69",
        "range": "14.69–14.70 (3)",
        "yiouPr2": "14.35",
        "vsYiou": "+2.38%",
        "mtk": "14.43",
        "vsMtk": "+1.81%"
      },
      {
        "metric": "A3 Prompt Mode (tok/s)",
        "current": "337.37",
        "range": "335.03–341.67 (3)",
        "yiouPr2": "327.94",
        "vsYiou": "+2.87%",
        "mtk": "199.75",
        "vsMtk": "+68.90%"
      },
      {
        "metric": "A3 incl. vision (tok/s)",
        "current": "203.97",
        "range": "202.93–205.78 (3)",
        "yiouPr2": "198.80",
        "vsYiou": "+2.60%",
        "mtk": "—",
        "vsMtk": "+2.11%"
      },
      {
        "metric": "A4 ViT (ms)",
        "current": "496.25",
        "range": "494.79–497.42 (3)",
        "yiouPr2": "507.10",
        "vsYiou": "-2.14%",
        "mtk": "430.00",
        "vsMtk": "+15.41%"
      },
      {
        "metric": "A5 TTFT runner (ms)",
        "current": "1260.19",
        "range": "1249.04–1267.22 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 init (s)",
        "current": "0.67",
        "range": "0.66–0.71 (3)",
        "yiouPr2": "0.73",
        "vsYiou": "-7.58%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "A8 swap (s)",
        "current": "0.40",
        "range": "0.39–0.42 (3)",
        "yiouPr2": "0.54",
        "vsYiou": "-25.15%",
        "mtk": "—",
        "vsMtk": "—"
      },
      {
        "metric": "wall_sec (s)",
        "current": "11.11",
        "range": "11.08–11.15 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "A1 Decode (record)",
        "value": "14.35"
      },
      {
        "label": "A1 Decode, cold (n = 1)",
        "value": "13.88"
      },
      {
        "label": "A2 Prefill, real tokens",
        "value": "203.70"
      },
      {
        "label": "A3 Prefill, Prompt Mode (record)",
        "value": "327.94"
      },
      {
        "label": "A3 Prefill, incl. vision",
        "value": "198.80"
      },
      {
        "label": "A4 ViT / image encode",
        "value": "507.10"
      },
      {
        "label": "A5 TTFT, runner-reported",
        "value": "1292.40"
      },
      {
        "label": "A6 TTFT, wall-clock per prompt",
        "value": "1828.00"
      },
      {
        "label": "A6 TTFT, from process start, warm",
        "value": "2742.00"
      },
      {
        "label": "A6 TTFT, from process start, cold (n = 1)",
        "value": "3656.00"
      },
      {
        "label": "A8 Prefill→decode swap",
        "value": "0.54"
      }
    ]
  },
  {
    "model": "whisper-base-8w16a",
    "category": "asr",
    "status": "runnable",
    "runner": "asr_cmdline_tool",
    "maxTokens": "128",
    "preformatter": "无",
    "mtkPromptMode": "",
    "deviation": "",
    "consistency": "YES",
    "knownIssue": "PR2 encoder +8.0% vs v26.0 (not applicable in single-image report); MTK publishes no image/runner build; like-for-like UNVERIFIED",
    "metrics": [
      {
        "metric": "A1 Decode (tok/s)",
        "current": "173.51",
        "range": "173.22–173.72 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "174.80",
        "vsMtk": "-0.74%"
      },
      {
        "metric": "B1 encoder (ms)",
        "current": "177.48",
        "range": "177.34–177.62 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "160.60",
        "vsMtk": "+10.51%"
      },
      {
        "metric": "wall_sec (s)",
        "current": "0.79",
        "range": "0.79–0.80 (3)",
        "yiouPr2": "—",
        "vsYiou": "—",
        "mtk": "—",
        "vsMtk": "—"
      }
    ],
    "referenceMetrics": [
      {
        "label": "Encoder (WAV loaded → encoder done)",
        "value": "174.50"
      },
      {
        "label": "Decode",
        "value": "169.00"
      },
      {
        "label": "TTFT (encoder + forced prefix)",
        "value": "198.50"
      }
    ]
  }
]

export const g720Pr2Deviations: Pr2Deviation[] = [
  {
    "model": "gemma3-1b",
    "problem": "MTK 随包脚本指定 --preformatter GemmaNoInput，被 runner 拒绝为 Invalid preformatter；去掉 preformatter 后 tokenizer 在初始化阶段挂死（420s 超时）。根因是 added_tokens.yaml 中 62 条纯空白 token 条目（id 107 起，值为 \\n、\\n\\n 等）。原脚本数据不可用（n=1 per case）。",
    "solution": "① 使用 Gemma3 对话模板格式化 10 个 prompt；② 移除 --preformatter（GemmaNoInput 无效）；③ 从 tokenizer added_tokens.yaml 删除 62 条纯空白条目（部署阶段自动完成，按原始文本行过滤，保留其余条目格式）；④ 保持 -m 250。修正后 4 轮全部成功，答案一致。",
    "comparability": "not like-for-like：tokenizer 改动会改变 token id、答案长度与耗时，故本次结果只作参考，不能与 MTK 发布值严格等价比较（本次 decode 25.77 vs MTK 26.44，−2.55%）。",
    "runs": [
      {
        "variant": "dev_gemma3_fix",
        "exitCode": "0",
        "wallClock": "109.4s",
        "answers": "10"
      }
    ]
  },
  {
    "model": "gemma3-4b",
    "problem": "MTK Yocto 配置引用的 DLA 文件名缺少 _hessian 中缀（如 ..._Overall_128t1024c_0.dla），而包内实际文件为 ..._Overall_hessian_128t1024c_0.dla，导致加载阶段报 Open file fail / Cannot load file，0.1s 内失败。Android 配置的文件名是正确的。此外该包同样含 62 条纯空白 tokenizer 条目，修复文件名后会在 tokenizer 阶段挂死。模板与 tokenizer 阶段原脚本未到达，其行为未验证。",
    "solution": "① 修正 Yocto YAML 中 DLA 路径（在 _Overall_ 后补 _hessian，匹配包内实际文件，部署阶段自动完成）；② 使用 Gemma3 对话模板；③ 移除 --preformatter；④ 删除 tokenizer 中 62 条纯空白条目；⑤ 保持 -m 250。修正后 4 轮全部成功，答案一致。",
    "comparability": "not like-for-like：tokenizer 与文件名修正改变了运行条件，与 MTK 发布值非严格等价（本次 decode 5.78 vs MTK 5.93，−2.49%）。",
    "runs": [
      {
        "variant": "dev_gemma3_fix",
        "exitCode": "0",
        "wallClock": "477.2s",
        "answers": "10"
      }
    ]
  },
  {
    "model": "llama3.2-1b",
    "problem": "MTK 随包脚本使用 --preformatter QwenNoInput，即把 Qwen（ChatML）模板套用到 Llama 3.2 模型上。这是模板误用，影响 prompt 分词（真实 prompt tokens 46–58），但包内脚本如此设定，MTK 发布值也基于此模板，故 literal run 作为 record。",
    "solution": "① record 保持 MTK 原样（QwenNoInput）；② 另跑 --preformatter Llama3NoInput deviation，真实 prompt tokens 降至 15–28，速度变化 ≤1.3%，但答案不同。两者独立记录，不静默替换。",
    "comparability": "模板差异对速度影响小（≤1.3%），但答案不同；报告同时保留 record 与 deviation 结论。",
    "runs": [
      {
        "variant": "dev_llama3_template",
        "exitCode": "0",
        "wallClock": "175.2s",
        "answers": "10"
      }
    ]
  },
  {
    "model": "llama3.2-3b",
    "problem": "两个问题：① 同 1B，MTK 脚本误用 Qwen（ChatML）模板；② Yocto YAML 的 stopToken 只设为 128001，MTK 原本注释掉的列表 [128001, 128008, 128009] 未启用，导致答案更容易触顶 （30/30 命中 512 token cap）。1B 包则带完整列表，疑似打包疏漏。",
    "solution": "① record 保持 MTK 原样（QwenNoInput + stopToken 128001）；② 另跑 --preformatter Llama3NoInput deviation；③ 补测启用 stopToken: [128001, 128008, 128009] 的变体（两种模板各跑一次），对比 cap 命中率、每答案耗时与 decode。",
    "comparability": "模板与 stop list 均影响答案长度与耗时；多项变体独立记录，不静默替换 record。",
    "runs": [
      {
        "variant": "dev_llama3_template",
        "exitCode": "0",
        "wallClock": "534.3s",
        "answers": "10"
      },
      {
        "variant": "dev_stop_list",
        "exitCode": "0",
        "wallClock": "536.2s",
        "answers": "10"
      }
    ]
  }
]
