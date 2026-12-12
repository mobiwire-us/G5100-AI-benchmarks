"""AOI OK/NG 分类 Web Demo — 商业化演示版。

左侧九宫格实时推理 / 右侧 Genio 720 性能监控 / 左右箭头快捷键
"""
import argparse
import base64
import csv
import io
import os
import platform
import re
import shutil
import tempfile
import time
from pathlib import Path

import numpy as np
import psutil
from flask import Flask, jsonify, render_template_string, request
from PIL import Image

import onnxruntime as ort

app = Flask(__name__)
SESSION = None
USE_NPU = False
GALLERIES = {}       # 图库集合：{"default": [...], "unseen": [...]}
ACTIVE = "default"   # 当前生效的图库名
GALLERY = []         # 指向当前图库的列表
PAGE_SIZE = 9
THRESHOLD = 0.2  # 判定阈值：NG 概率 >= 该值即判 NG（生产环境优先降低漏检）
STATS = {"total_inferences": 0, "total_time_ms": 0.0, "start_time": time.time()}

EP_VERSION = os.environ.get("AOI_EP_VERSION", "v0.4.0")
RUNTIME = {
    "ort": ort.__version__, "providers": [], "ep": "CPUExecutionProvider",
    "ep_registered": False, "ep_lib": "", "ep_version": EP_VERSION,
    "arch": "", "chip": "", "os": "", "neuron": False,
}


def probe_platform():
    """采集平台信息：SoC 型号、架构、OS、Neuron runtime 是否存在。"""
    info = {"arch": platform.machine(), "chip": "", "os": "", "neuron": False}
    for p in ("/proc/device-tree/model", "/sys/firmware/devicetree/base/model"):
        try:
            m = Path(p).read_text(errors="ignore").replace("\x00", "").strip()
            if m:
                info["chip"] = m
                break
        except Exception:
            pass
    if not info["chip"]:
        try:
            for line in Path("/proc/cpuinfo").read_text(errors="ignore").splitlines():
                low = line.lower()
                if low.startswith("model name") or low.startswith("hardware"):
                    info["chip"] = line.split(":", 1)[1].strip()
                    break
        except Exception:
            pass
    info["chip"] = info["chip"] or platform.processor() or "unknown"
    try:
        info["os"] = f"{platform.system()} {platform.release()}"
    except Exception:
        pass
    for name in ("libneuron.so", "libneuronrt.so", "libneuron_rt.so", "libneuron_hal.so"):
        try:
            import ctypes
            ctypes.CDLL(name)
            info["neuron"] = True
            break
        except Exception:
            continue
    return info


def init_session(model_path, ep):
    global SESSION, USE_NPU
    so = ort.SessionOptions()
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    providers = ["CPUExecutionProvider"]
    if ep == "neuropilot":
        ep_lib = Path(__file__).parent / "lib" / "libonnxruntime_providers_neuropilot.so"
        RUNTIME["ep_lib"] = ep_lib.name
        try:
            # v0.4.0 起：缺少 Neuron runtime 会直接注册失败，需显式兜底
            ort.register_execution_provider_library("NeuroPilot", str(ep_lib))
            providers = ["NeuroPilot", "CPUExecutionProvider"]
            RUNTIME["ep_registered"] = True
        except Exception as e:
            print(f"[app] NeuroPilot EP 注册失败，回退 CPU: {e}")
    SESSION = ort.InferenceSession(str(model_path), so, providers=providers)
    active = SESSION.get_providers()
    USE_NPU = "NeuroPilot" in active
    RUNTIME["providers"] = active
    RUNTIME["ep"] = "NeuroPilot" if USE_NPU else "CPUExecutionProvider"
    RUNTIME.update(probe_platform())
    print(f"[app] providers={active} npu={USE_NPU}")
    print(f"[app] platform arch={RUNTIME['arch']} chip={RUNTIME['chip']} neuron={RUNTIME['neuron']}")


def preprocess(image):
    img = image.convert("RGB").resize((256, 256), Image.BILINEAR)
    left = (256 - 224) // 2
    img = img.crop((left, left, left + 224, left + 224))
    x = np.array(img, dtype=np.float32).transpose(2, 0, 1) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)
    return ((x - mean) / std)[None, ...]


def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def predict_batch(images):
    xs = np.concatenate([preprocess(im) for im in images], axis=0)
    t0 = time.time()
    out = SESSION.run(["output"], {"input": xs})[0]
    elapsed = (time.time() - t0) * 1000
    STATS["total_inferences"] += len(images)
    STATS["total_time_ms"] += elapsed
    return softmax(out), elapsed


def load_gallery(csv_path):
    global GALLERY, GALLERIES, ACTIVE
    df = pd_read_csv(csv_path)
    base = Path(__file__).resolve().parent
    items = []
    for _, r in df.iterrows():
        p = Path(r.image_path)
        if not p.is_absolute():
            p = base / p
        if p.exists():
            items.append((str(p), int(r.is_true_ng), str(r.get("category", ""))))
    GALLERY = items
    GALLERIES[ACTIVE] = items
    print(f"[app] gallery[{ACTIVE}] {len(GALLERY)} 张")


def load_unseen(csv_path):
    """载入未标注图集（truth=-1，不参与一致率统计）。"""
    p = Path(csv_path)
    if not p.exists():
        print(f"[app] 未找到 {p}，跳过未标注图集")
        return
    base = Path(__file__).resolve().parent
    items = []
    with open(p, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            q = Path(r["image_path"])
            if not q.is_absolute():
                q = base / q
            if q.exists():
                items.append((str(q), int(r.get("is_true_ng", -1)), "unseen"))
    GALLERIES["unseen"] = items
    print(f"[app] gallery[unseen] {len(items)} 张")


def pd_read_csv(path):
    import pandas as pd
    return pd.read_csv(path, encoding="utf-8-sig")


def get_system_info():
    """采集系统性能信息（兼容 Genio 720 / 普通 Linux）。"""
    # CPU
    cpu_percent = psutil.cpu_percent(interval=None)
    cpu_freqs = []
    try:
        freqs = psutil.cpu_freq(percpu=True)
        cpu_freqs = [f.current for f in freqs if f and f.current]
    except Exception:
        pass
    if not cpu_freqs:
        try:
            cpu_freqs = [int(open(f"/sys/devices/system/cpu/cpu{i}/cpufreq/scaling_cur_freq").read()) / 1000
                         for i in range(psutil.cpu_count()) if os.path.exists(f"/sys/devices/system/cpu/cpu{i}/cpufreq/scaling_cur_freq")]
        except Exception:
            pass
    cpu_freq_avg = sum(cpu_freqs) / len(cpu_freqs) if cpu_freqs else 0

    # 内存
    mem = psutil.virtual_memory()

    # 温度：逐个 thermal zone 读取内核暴露的真实传感器值
    temps, temp_zones = [], []
    for tz in sorted(Path("/sys/class/thermal").glob("thermal_zone*/temp")):
        try:
            t = int(tz.read_text().strip()) / 1000.0
        except Exception:
            continue
        if not (20 < t < 120):
            continue
        ztype = ""
        try:
            ztype = (tz.parent / "type").read_text().strip()
        except Exception:
            pass
        temps.append(t)
        temp_zones.append({"name": tz.parent.name, "type": ztype, "c": round(t, 1)})

    # GPU/NPU（Genio 720 上尝试读取，读不到返回 None）
    gpu_usage, npu_usage, gpu_freq, npu_freq = None, None, None, None
    for pattern, is_freq in [
        ("/sys/class/devfreq/*gpu*/cur_freq", True),
        ("/sys/class/devfreq/*mdla*/cur_freq", True),
        ("/sys/class/devfreq/*apu*/cur_freq", True),
        ("/sys/kernel/debug/ged/hal/gpu_utilization", False),
    ]:
        pass  # 实际部署时按平台填充

    uptime = time.time() - STATS["start_time"]
    avg_infer = STATS["total_time_ms"] / max(STATS["total_inferences"], 1)
    return {
        "cpu_percent": round(cpu_percent, 1),
        "cpu_freq_mhz": round(cpu_freq_avg, 0),
        "cpu_cores": psutil.cpu_count(),
        "mem_percent": round(mem.percent, 1),
        "mem_used_gb": round(mem.used / 1024**3, 2),
        "mem_total_gb": round(mem.total / 1024**3, 2),
        "temp_c": round(max(temps), 1) if temps else None,
        "temp_all": [round(t, 1) for t in temps[:4]],
        "temp_zones": temp_zones,
        "gpu_percent": gpu_usage,
        "gpu_freq_mhz": gpu_freq,
        "npu_percent": npu_usage,
        "npu_freq_mhz": npu_freq,
        "provider": SESSION.get_providers()[0],
        "npu_enabled": USE_NPU,
        "total_inferences": STATS["total_inferences"],
        "avg_infer_ms": round(avg_infer, 1),
        "uptime_s": int(uptime),
    }


HTML = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AOI 智能检测系统 — Genio 720 Demo</title>
<style>
:root{--bg:#0a1006;--panel:#131a0e;--panel2:#1a2314;--fg:#e6f0dc;--muted:#8a9a7e;--ng:#f85149;--ok:#3fb950;--ng-border:#a35f5a;--ok-border:#4e8760;--accent:#85fe00;--line:#26311c;--warn:#c8d43a;--detail-fg:#b1c4a4;--btn-hover-fg:#0a1006;--truth-bg:rgba(0,0,0,.75);--truth-fg:#e6f0dc}
html[data-theme="mobi"]{--bg:#f2f6ec;--panel:#ffffff;--panel2:#e8efe0;--fg:#1a2412;--muted:#5f6e52;--accent:#4e9c00;--line:#d2ddc4;--warn:#8a7a00;--detail-fg:#45513b;--btn-hover-fg:#fff;--truth-bg:rgba(255,255,255,.92);--truth-fg:#1a2412}
html[data-theme="mobi"] .card.ng{box-shadow:inset 0 0 30px rgba(163,95,90,.10),inset 0 0 6px rgba(163,95,90,.16)}
html[data-theme="mobi"] .card.ok{box-shadow:inset 0 0 30px rgba(78,135,96,.09),inset 0 0 6px rgba(78,135,96,.14)}
.themeBtn{background:var(--panel2);color:var(--accent);border:1px solid var(--line);padding:4px 10px;border-radius:4px;font-size:10px;font-weight:600;cursor:pointer;min-width:52px;margin-left:6px}
.themeBtn:hover{border-color:var(--accent)}
*{box-sizing:border-box}html,body{height:100%;overflow:hidden}
body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,"Segoe UI",sans-serif;padding:10px 14px;display:flex;flex-direction:column}
.header{display:flex;justify-content:space-between;align-items:center;padding-bottom:8px;border-bottom:1px solid var(--line);flex-shrink:0}
.brand{display:flex;align-items:center;gap:10px}
.logo{height:34px;width:auto;max-width:120px;object-fit:contain}
html[data-theme="mobi"] .logo{filter:brightness(.72) saturate(1.25)}
html[data-theme="mobi"] .card .verdict{text-shadow:none}
.brand h1{font-size:16px;margin:0;font-weight:600}
.brand .sub{font-size:10px;color:var(--muted)}
.status{display:flex;align-items:center;gap:14px;font-size:11px}
.dot{width:7px;height:7px;border-radius:50%;background:var(--ok);display:inline-block;margin-right:4px;box-shadow:0 0 6px var(--ok)}
.langBtn{background:var(--panel2);color:var(--accent);border:1px solid var(--line);padding:4px 10px;border-radius:4px;font-size:10px;font-weight:600;cursor:pointer;min-width:52px}
.langBtn:hover{border-color:var(--accent)}
.main{display:flex;gap:12px;flex:1;min-height:0;margin-top:8px}
.left{flex:1;display:flex;flex-direction:column;min-width:0}
.right{width:270px;display:flex;flex-direction:column;gap:8px;flex-shrink:0;overflow-y:auto}
.minitabs{display:flex;gap:4px;margin-bottom:8px}
.mtab{flex:1;background:var(--panel2);border:1px solid transparent;color:var(--muted);font-size:10px;font-weight:600;padding:4px 0;border-radius:4px;cursor:pointer;font-family:inherit;transition:color .12s,border-color .12s}
.mtab:hover{color:var(--fg)}
.mtab.active{color:var(--accent);border-color:var(--accent)}
.mpane{display:none}
.mpane.active{display:block}
.grid{display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(3,1fr);gap:14px;padding:0 18px 18px;flex:1;min-height:0;transition:opacity .12s}
.grid.fading{opacity:.3}
.card{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:5px;display:flex;flex-direction:column;min-height:0;animation:fadeIn .2s ease;position:relative;overflow:hidden}
.card.ng{border-color:var(--ng-border);box-shadow:inset 0 0 38px rgba(163,95,90,.16),inset 0 0 8px rgba(163,95,90,.26)}
.card.ok{border-color:var(--ok-border);box-shadow:inset 0 0 38px rgba(78,135,96,.14),inset 0 0 8px rgba(78,135,96,.22)}
@keyframes fadeIn{from{opacity:.5}to{opacity:1}}
.card .imgbox{flex:1;min-height:0;background:#000;border-radius:3px;overflow:hidden;display:flex;align-items:center;justify-content:center;position:relative}
.truth.unknown{background:var(--panel2);color:var(--muted)}
.card.ng .imgbox::after{content:'';position:absolute;inset:0;box-shadow:inset 0 0 42px rgba(163,95,90,.22);pointer-events:none}
.card.ok .imgbox::after{content:'';position:absolute;inset:0;box-shadow:inset 0 0 42px rgba(78,135,96,.18);pointer-events:none}
.card img{width:100%;height:100%;object-fit:contain}
.card .imgbox img{cursor:pointer;transition:filter .15s}
.card .imgbox img:hover{filter:brightness(1.18)}
.card.busy{opacity:.55}
.card.busy .verdict{color:var(--muted)!important;text-shadow:none!important}
.card.flash{animation:pulseAccent .9s ease}
@keyframes pulseAccent{0%{box-shadow:0 0 0 0 var(--accent)}35%{box-shadow:0 0 0 3px var(--accent)}100%{box-shadow:0 0 0 0 transparent}}
.card .single{position:absolute;top:5px;right:6px;font-size:9px;font-weight:700;letter-spacing:.4px;padding:1px 5px;border-radius:3px;background:var(--accent);color:var(--btn-hover-fg);opacity:0;transition:opacity .2s}
.card.single-shot .single{opacity:1}
.card .info{padding-top:6px;flex-shrink:0}
.card .row1{display:flex;justify-content:space-between;align-items:center;padding:0 2px}
.card .verdict{font-size:22px;font-weight:900;letter-spacing:.5px;line-height:1}
.card .verdict.ng{color:var(--ng);text-shadow:0 0 12px rgba(248,81,73,.6)}
.card .verdict.ok{color:var(--ok);text-shadow:0 0 12px rgba(63,185,80,.5)}
.card .conf{font-size:11px;color:var(--muted);font-weight:600}
.card .bar{height:5px;background:var(--line);border-radius:3px;margin-top:6px;overflow:hidden}
.card .bar>div{height:100%;border-radius:3px;transition:width .3s}
.card .detail{display:flex;justify-content:space-between;font-size:11px;color:var(--detail-fg);margin-top:5px;font-weight:600;font-variant-numeric:tabular-nums}
.card .detail .pct{color:var(--fg);font-weight:700}
.card .reason{font-size:10px;color:var(--warn);margin-top:4px;font-weight:600;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.truth{position:absolute;top:5px;left:5px;font-size:10px;padding:2px 6px;border-radius:3px;background:var(--truth-bg);color:var(--truth-fg);z-index:2;font-weight:600}
.truth.hit{color:var(--ok)}.truth.miss{color:var(--ng)}
.ctrl{display:flex;justify-content:center;align-items:center;gap:14px;margin:6px 0 0;flex-shrink:0}
button{background:var(--panel2);color:var(--fg);border:1px solid var(--line);padding:6px 18px;border-radius:5px;font-size:12px;cursor:pointer}
button:hover:not(:disabled){background:var(--accent);color:var(--btn-hover-fg);border-color:var(--accent)}
button:disabled{opacity:.35;cursor:not-allowed}
.page{font-size:12px;color:var(--muted);min-width:130px;text-align:center}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px}
.panel h3{font-size:11px;margin:0 0 8px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}
.metric{display:flex;justify-content:space-between;align-items:center;margin:5px 0;font-size:11px}
.metric .val{font-weight:600;font-variant-numeric:tabular-nums}
.meter{height:4px;background:var(--line);border-radius:2px;margin-top:3px;overflow:hidden}
.meter>div{height:100%;transition:width .4s}
.chip{display:inline-block;padding:2px 6px;border-radius:3px;font-size:9px;font-weight:600}
.chip.on{background:rgba(63,185,80,.15);color:var(--ok)}
.chip.off{background:rgba(139,148,158,.15);color:var(--muted)}
.big{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums}
.autobox{display:inline-flex;align-items:center;gap:5px;font-size:11px;color:var(--muted);margin-left:6px}
.autobox select{background:var(--panel2);color:var(--fg);border:1px solid var(--line);border-radius:4px;padding:4px 6px;font-size:11px;cursor:pointer}
.footer{display:flex;justify-content:space-between;align-items:center;padding:6px 4px 2px;border-top:1px solid var(--line);font-size:10px;color:var(--muted);flex-shrink:0;margin-top:6px}
.foot-brand{color:var(--accent);font-weight:600}
.foot-right{display:flex;align-items:center;gap:8px}
.foot-right .sep{color:var(--line)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.mini{background:var(--panel2);border-radius:4px;padding:6px;text-align:center}
.mini .l{font-size:9px;color:var(--muted)}
.mini .v{font-size:14px;font-weight:700;margin-top:2px}
.hint{font-size:9px;color:var(--muted);text-align:center;margin-top:4px}
</style></head><body>
<div class="header">
<div class="brand"><img class="logo" src="/logo" alt="logo"><div><h1 data-i18n="title">SMT AOI 复判系统</h1><div class="sub">MediaTek Genio 720 · Edge AI Demo</div></div></div>
<div class="status"><span><span class="dot"></span><span data-i18n="running">系统运行中</span></span><span id="uptime">00:00</span><span class="chip {{ 'on' if npu else 'off' }}" id="npuChip">{{ 'NPU ACTIVE' if npu else 'CPU MODE' }}</span><button class="themeBtn" id="themeBtn" onclick="toggleTheme()">Theme</button><button class="langBtn" id="langBtn" onclick="toggleLang()">EN</button></div>
</div>
<div class="main">
<div class="left">
<div class="grid" id="grid"></div>
<div class="ctrl">
<button id="prev" onclick="go(-1)">◀ <span data-i18n="prev">Prev</span></button>
<span class="page" id="page">Page 1 / {{ pages }}</span>
<button id="next" onclick="go(1)"><span data-i18n="next">Next</span> ▶</button>
<span class="autobox"><span data-i18n="gallerySet">图集</span>
<select id="galSel" onchange="switchGallery(this.value)">
<option value="default" data-i18n="galDefault">人工确认 723</option>
<option value="unseen" data-i18n="galUnseen">未标注 1000</option>
</select></span>
<span class="autobox"><span data-i18n="autoPlay">Auto-play</span>
<select id="autoSel" onchange="setAuto()">
<option value="0" selected data-i18n="none">Off</option>
<option value="3">3s</option><option value="5">5s</option>
<option value="10">10s</option><option value="20">20s</option><option value="30">30s</option>
</select></span>
</div>
<div class="hint" data-i18n="hint">← → arrow keys · Real-time inference per page</div>
</div>
<div class="right">
<div class="panel">
<h3 data-i18n="platform">平台状态 · Genio 720</h3>
<div class="grid2">
<div class="mini"><div class="l" data-i18n="cpuUse">CPU 占用</div><div class="v" id="cpuVal">--</div></div>
<div class="mini"><div class="l" data-i18n="cpuFreq">CPU 频率</div><div class="v" id="freqVal">--</div></div>
<div class="mini"><div class="l" data-i18n="temp">芯片温度</div><div class="v" id="tempVal">--</div></div>
<div class="mini"><div class="l" data-i18n="memUse">内存占用</div><div class="v" id="memVal">--</div></div>
</div>
<div class="meter"><div id="cpuBar" style="background:var(--accent);width:0"></div></div>
</div>
<div class="panel">
<h3 data-i18n="aiEngine">AI 推理引擎</h3>
<div class="metric"><span data-i18n="provider">Execution Provider</span><span class="val" id="provider" style="color:var(--accent)">{{ 'NeuroPilot NPU' if npu else 'ONNX Runtime CPU' }}</span></div>
<div class="metric"><span data-i18n="infMode">推理模式</span><span class="val">Real-time Batch×9</span></div>
<div class="metric"><span data-i18n="threshold">判定阈值</span><span class="val" style="color:var(--warn)">{{ '%.2f'|format(thr) }}</span></div>
<div class="metric"><span data-i18n="totalInf">累计推理</span><span class="val" id="totalInf">0</span></div>
<div class="metric"><span data-i18n="avgMs">平均耗时/张</span><span class="val" id="avgMs">-- ms</span></div>
</div>
<div class="panel">
<h3 data-i18n="runtimeEnv">运行时环境 · On-Device</h3>
<div class="metric"><span data-i18n="ortVer">ONNX Runtime</span><span class="val" id="rtOrt">--</span></div>
<div class="metric"><span data-i18n="epVer">NeuroPilot EP</span><span class="val" id="rtEp">--</span></div>
<div class="metric"><span data-i18n="provList">Providers</span><span class="val" id="rtProv" style="font-size:9px">--</span></div>
<div class="metric"><span data-i18n="neuronRt">Neuron Runtime</span><span class="val" id="rtNeuron">--</span></div>
<div class="metric"><span data-i18n="soc">SoC</span><span class="val" id="rtChip" style="font-size:9px">--</span></div>
<div class="metric"><span data-i18n="archInfo">架构</span><span class="val" id="rtArch">--</span></div>
<div class="metric"><span data-i18n="osVer">系统</span><span class="val" id="rtOs" style="font-size:9px">--</span></div>
</div>
<div class="panel">
<h3 data-i18n="modelInfo">模型内部信息</h3>
<div class="minitabs">
<button class="mtab active" data-mpane="ver" onclick="switchMTab('ver')" data-i18n="tabMetric">版本 · 指标</button>
<button class="mtab" data-mpane="struct" onclick="switchMTab('struct')" data-i18n="tabStruct">内部结构</button>
</div>
<div class="mpane active" id="mpane-ver">
<div class="metric"><span data-i18n="modelVersion">版本</span><span class="val" style="color:var(--accent);font-size:13px" id="miVer">--</span></div>
<div class="metric"><span data-i18n="trainedAt">训练日期</span><span class="val" id="miTrained">--</span></div>
<div class="metric"><span data-i18n="trainSamples">训练样本</span><span class="val" id="miSamples">--</span></div>
<div class="metric"><span data-i18n="valAuc">验证 AUC</span><span class="val" style="color:var(--ok);font-weight:700" id="miAuc">--</span></div>
<div class="metric"><span data-i18n="defaultThr">默认阈值</span><span class="val" id="miDefThr">--</span></div>
<div class="metric"><span data-i18n="framework">训练框架</span><span class="val" id="miFramework" style="font-size:9px">--</span></div>
<div class="metric"><span data-i18n="datasetName">数据集</span><span class="val" id="miDataset" style="font-size:9px">--</span></div>
</div>
<div class="mpane" id="mpane-struct">
<div class="metric"><span data-i18n="architecture">网络结构</span><span class="val" id="miArch">--</span></div>
<div class="metric"><span data-i18n="params">参数量</span><span class="val" id="miParams">--</span></div>
<div class="metric"><span data-i18n="layers">层数</span><span class="val" id="miLayers">--</span></div>
<div class="metric"><span data-i18n="inputShape">输入</span><span class="val" id="miInput">--</span></div>
<div class="metric"><span data-i18n="outputShape">输出</span><span class="val" id="miOutput">--</span></div>
<div class="metric"><span data-i18n="modelSize">模型大小</span><span class="val" id="miSize">--</span></div>
<div class="metric"><span data-i18n="opset">ONNX Opset</span><span class="val" id="miOpset">--</span></div>
<div class="metric"><span data-i18n="inferCount">本次推理节点数</span><span class="val" id="miNodes">--</span></div>
</div>
</div>
<div class="panel">
<h3 data-i18n="clsStat">分类统计（本页）</h3>
<div class="metric"><span data-i18n="pageNG">本页真NG</span><span class="val" style="color:var(--ng)" id="pgNg">--</span></div>
<div class="metric"><span data-i18n="pageOK">本页真OK</span><span class="val" style="color:var(--ok)" id="pgOk">--</span></div>
<div class="metric"><span data-i18n="agree">预测一致率</span><span class="val" id="pgAgree">--</span></div>
</div>
</div>
</div>
<footer class="footer">
<div class="foot-left"><span class="foot-brand">SMT AOI Review System</span> · MediaTek Genio 720 Edge AI</div>
<div class="foot-right"><span id="footTime">--:--:--</span><span class="sep">|</span><span data-i18n="footModel">Model V3 · ResNet18 · ONNX Runtime</span></div>
</footer>
<script>
let PAGES={{pages}};let cur=0;let lang='en';
const I18N={
 zh:{title:'SMT AOI 复判系统',running:'系统运行中',prev:'上一页',next:'下一页',hint:'← → 键翻页 · 每次翻页实时模型推理 · 双击图片重新推理',dblHint:'双击重新推理',
  platform:'平台状态 · Genio 720',cpuUse:'CPU 占用',cpuFreq:'CPU 频率',temp:'芯片温度',memUse:'内存占用',
  aiEngine:'AI 推理引擎',provider:'Execution Provider',infMode:'推理模式',threshold:'判定阈值',totalInf:'累计推理',avgMs:'平均耗时/张',
  model:'模型',page:'第 {p} / {n} 页',inferring:' · 推理中',
  truth:'真值',noLabel:'未标注',gallerySet:'图集',galDefault:'人工确认 723',galUnseen:'未标注 1000',conf:'置信',confH:'高',confM:'中',confL:'低',trueNG:'真NG',
  tabMetric:'版本 · 指标',tabStruct:'内部结构',modelVersion:'版本',trainedAt:'训练日期',trainSamples:'训练样本',valAuc:'验证 AUC',defaultThr:'默认阈值',framework:'训练框架',datasetName:'数据集',runtimeEnv:'运行时环境 · On-Device',ortVer:'ONNX Runtime',epVer:'NeuroPilot EP',provList:'Providers',neuronRt:'Neuron Runtime',soc:'SoC',archInfo:'架构',osVer:'系统',epOk:'已注册',epMissing:'未注册',neuronYes:'已安装',neuronNo:'未检测到',modelInfo:'模型内部信息',architecture:'网络结构',params:'参数量',layers:'层数',inputShape:'输入',outputShape:'输出',
  modelSize:'模型大小',opset:'ONNX Opset',inferCount:'推理节点数',clsStat:'分类统计（本页）',pageNG:'本页真NG',pageOK:'本页真OK',agree:'预测一致率',
  basis:'依据',autoPlay:'自动翻页',interval:'间隔',none:'不自动',footModel:'模型 V3 · ResNet18 · ONNX Runtime',defects:{缺件:'缺件',翻件:'翻件',偏位:'偏位',少锡:'少锡',短路:'散锡/短路',散锡:'散锡',读取失败:'读取失败',无非空区域:'无可识别区域',目标过小:'目标过小',未检出明显缺陷特征:'未检出明显缺陷'}},
 en:{title:'SMT AOI Review System',running:'System Online',prev:'Prev',next:'Next',hint:'← → arrow keys · Real-time inference per page · double-click to re-infer',dblHint:'Double-click to re-infer',
  platform:'Platform Status · Genio 720',cpuUse:'CPU Usage',cpuFreq:'CPU Freq',temp:'Chip Temp',memUse:'Memory',
  aiEngine:'AI Inference Engine',provider:'Execution Provider',infMode:'Inference Mode',threshold:'Threshold',totalInf:'Total Inferences',avgMs:'Avg ms/img',
  model:'Model',page:'Page {p} / {n}',inferring:' · Inferring',
  truth:'GT',noLabel:'Unlabelled',gallerySet:'Gallery',galDefault:'Labelled 723',galUnseen:'Unseen 1000',conf:'Conf',confH:'High',confM:'Med',confL:'Low',trueNG:'True NG',
  tabMetric:'Version · Metrics',tabStruct:'Structure',modelVersion:'Version',trainedAt:'Trained',trainSamples:'Train Samples',valAuc:'Val AUC',defaultThr:'Default Thresh',framework:'Framework',datasetName:'Dataset',runtimeEnv:'Runtime · On-Device',ortVer:'ONNX Runtime',epVer:'NeuroPilot EP',provList:'Providers',neuronRt:'Neuron Runtime',soc:'SoC',archInfo:'Arch',osVer:'OS',epOk:'registered',epMissing:'not registered',neuronYes:'installed',neuronNo:'not found',modelInfo:'Model Internals',architecture:'Architecture',params:'Parameters',layers:'Layers',inputShape:'Input',outputShape:'Output',
  modelSize:'Model Size',opset:'ONNX Opset',inferCount:'Graph Nodes',clsStat:'Page Statistics',pageNG:'True NG',pageOK:'True OK',agree:'Agreement',
  basis:'Basis',autoPlay:'Auto-play',interval:'Interval',none:'Off',footModel:'Model V3 · ResNet18 · ONNX Runtime',defects:{缺件:'Missing',翻件:'Flipped',偏位:'Misaligned',少锡:'Insufficient Solder',短路:'Bridge',散锡:'Solder Spatter',读取失败:'Read Error',无非空区域:'No Region',目标过小:'Too Small',未检出明显缺陷特征:'No Obvious Defect'}}
};
function t(k){return I18N[lang][k]||k;}
function trReason(r){if(!r)return '';return I18N[lang].defects[r]||r;}
function applyLang(){
 document.getElementById('langBtn').textContent=lang==='zh'?'EN':'中';
 document.querySelectorAll('[data-i18n]').forEach(el=>{const k=el.getAttribute('data-i18n');if(I18N[lang][k])el.textContent=I18N[lang][k];});
 if(window._lastData)render(window._lastData);
 if(_runtime)applyRuntime(_runtime);
 updatePageLabel(cur,false);
}
function toggleLang(){lang=lang==='zh'?'en':'zh';applyLang();}
// 主题切换：dark（蓝）/ mobi（绿）
let theme=localStorage.getItem('aoi_theme')||'dark';
function applyTheme(){
 document.documentElement.setAttribute('data-theme',theme);
 document.getElementById('themeBtn').textContent=theme==='dark'?'Light':'Dark';
 localStorage.setItem('aoi_theme',theme);
}
function toggleTheme(){theme=theme==='dark'?'mobi':'dark';applyTheme();}
// 图集切换
function switchGallery(name){
 fetch('/gallery/'+name).then(r=>r.json()).then(d=>{
  if(d.error){return;}
  PAGES=d.pages;cur=0;load(0);
 });
}
// 模型面板内切换：版本·指标 / 内部结构
function switchMTab(name){
 document.querySelectorAll('.mtab').forEach(b=>b.classList.toggle('active',b.dataset.mpane===name));
 document.querySelectorAll('.mpane').forEach(el=>el.classList.toggle('active',el.id==='mpane-'+name));
}
// 自动翻页
let autoTimer=null;
function setAuto(){
 const v=document.getElementById('autoSel').value;
 if(autoTimer){clearInterval(autoTimer);autoTimer=null;}
 if(v>0){
  autoTimer=setInterval(()=>{if(cur>=PAGES-1)cur=0;else cur=cur+1;load(cur);},parseInt(v)*1000);
 }
}
function cardHTML(it,pos){
 const c=it.pred===1?'ng':'ok';
 const known=it.truth>=0;
 const truth=known?(it.truth===1?t('trueNG'):'OK'):t('noLabel');
 const hit=known?it.pred===it.truth:null;
 const tcls=known?(hit?'hit':'miss'):'unknown';
 const mark=known?(hit?'✓':'✗'):'';
 const conf=it.p>=0.9||it.p<=0.1?t('confH'):(it.p>=0.7||it.p<=0.3?t('confM'):t('confL'));
 return `<div class="card ${c}" data-pos="${pos}"><span class="single">1x</span><div class="truth ${tcls}">${t('truth')}:${truth} ${mark}</div><div class="imgbox"><img src="${it.img}" title="${t('dblHint')}"></div><div class="info"><div class="row1"><span class="verdict ${c}">${it.label}</span><span class="conf">${t('conf')}${conf}</span></div><div class="bar"><div style="width:${it.p*100}%;background:${c==='ng'?'var(--ng)':'var(--ok)'}"></div></div><div class="detail"><span class="pct">P(NG) ${(it.p*100).toFixed(1)}%</span><span>${it.time_ms.toFixed(0)}ms</span></div></div></div>`;
}
function render(d){
 window._lastData=d;
 document.getElementById('grid').innerHTML=d.items.map((it,i)=>cardHTML(it,i)).join('');
 // 本页统计
 const kn=d.items.filter(it=>it.truth>=0);
 const ng=kn.filter(it=>it.truth===1).length;
 const agree=kn.filter(it=>it.pred===it.truth).length;
 document.getElementById('pgNg').textContent=kn.length?ng:'--';
 document.getElementById('pgOk').textContent=kn.length?kn.length-ng:'--';
 document.getElementById('pgAgree').textContent=kn.length?(agree/kn.length*100).toFixed(0)+'%':'--';
}
let _runtime=null;
function applyRuntime(d){
 document.getElementById('rtOrt').textContent=d.ort;
 document.getElementById('rtEp').textContent=d.ep_registered?(d.ep_version+' · '+t('epOk')):t('epMissing');
 document.getElementById('rtEp').style.color=d.ep_registered?'var(--ok)':'var(--muted)';
 document.getElementById('rtProv').textContent=(d.providers||[]).join(' → ')||'--';
 document.getElementById('rtNeuron').textContent=d.neuron?t('neuronYes'):t('neuronNo');
 document.getElementById('rtNeuron').style.color=d.neuron?'var(--ok)':'var(--warn)';
 document.getElementById('rtChip').textContent=d.chip||'--';
 document.getElementById('rtArch').textContent=d.arch||'--';
 document.getElementById('rtOs').textContent=d.os||'--';
 document.getElementById('provider').textContent=d.ep==='NeuroPilot'?('NeuroPilot '+d.ep_version):d.ep;
}
fetch('/runtime').then(r=>r.json()).then(d=>{_runtime=d;applyRuntime(d);});
fetch('/modelinfo').then(r=>r.json()).then(d=>{
 document.getElementById('miArch').textContent=d.arch;
 document.getElementById('miParams').textContent=d.params;
 document.getElementById('miLayers').textContent=d.layers;
 document.getElementById('miInput').textContent=d.input;
 document.getElementById('miOutput').textContent=d.output;
 document.getElementById('miSize').textContent=d.size;
 document.getElementById('miOpset').textContent=d.opset;
 document.getElementById('miNodes').textContent=d.nodes;
 document.getElementById('miVer').textContent=d.version;
 document.getElementById('miTrained').textContent=d.trained;
 document.getElementById('miSamples').textContent=d.train_samples;
 document.getElementById('miAuc').textContent=d.val_auc;
 document.getElementById('miDefThr').textContent=d.default_thr;
 document.getElementById('miFramework').textContent=d.framework;
 document.getElementById('miDataset').textContent=d.dataset;
});
function updatePageLabel(p,inferring){
 document.getElementById('page').textContent=t('page').replace('{p}',p+1).replace('{n}',PAGES)+(inferring?t('inferring'):'');
}
function go(d){const n=cur+d;if(n<0||n>=PAGES)return;load(n);}
function load(p){
 cur=p;
 updatePageLabel(p,true);
 document.getElementById('prev').disabled=true;document.getElementById('next').disabled=true;
 const grid=document.getElementById('grid');grid.classList.add('fading');
 fetch('/page/'+p).then(r=>r.json()).then(d=>{
  render(d);grid.classList.remove('fading');
  updatePageLabel(p,false);
  document.getElementById('prev').disabled=p===0;document.getElementById('next').disabled=p===PAGES-1;
 });
}
document.addEventListener('keydown',e=>{if(e.key==='ArrowRight')go(1);else if(e.key==='ArrowLeft')go(-1);});
// 双击图片：对该张单独重新推理，显示单张真实耗时
document.getElementById('grid').addEventListener('dblclick',e=>{
 const img=e.target.closest('.imgbox img');
 if(!img)return;
 const card=img.closest('.card');
 if(card)reInfer(card,parseInt(card.dataset.pos,10));
});
function reInfer(card,pos){
 if(card.classList.contains('busy')||isNaN(pos))return;
 card.classList.add('busy');
 const v=card.querySelector('.verdict');
 const old=v?v.textContent:'';
 if(v)v.textContent='…';
 fetch(`/infer_one?page=${cur}&pos=${pos}`).then(r=>r.json()).then(d=>{
  if(d.error){if(v)v.textContent=old;card.classList.remove('busy');return;}
  const holder=document.createElement('div');
  holder.innerHTML=cardHTML(d,pos);
  const nc=holder.firstElementChild;
  nc.classList.add('busy','single-shot');
  card.replaceWith(nc);
  requestAnimationFrame(()=>{nc.classList.remove('busy');nc.classList.add('flash');});
 }).catch(()=>{if(v)v.textContent=old;card.classList.remove('busy');});
}
function updateSys(){
 fetch('/sysinfo').then(r=>r.json()).then(d=>{
  document.getElementById('cpuVal').textContent=d.cpu_percent+'%';
  document.getElementById('cpuBar').style.width=d.cpu_percent+'%';
  document.getElementById('freqVal').textContent=d.cpu_freq_mhz?d.cpu_freq_mhz+'M':'--';
  document.getElementById('tempVal').textContent=d.temp_c?d.temp_c+'°C':'--';
  document.getElementById('tempVal').title=(d.temp_zones||[]).map(z=>`${z.type||z.name}: ${z.c}°C`).join(' | ')||'no thermal zone';
  document.getElementById('memVal').textContent=d.mem_percent+'%';
  document.getElementById('totalInf').textContent=d.total_inferences;
  document.getElementById('avgMs').textContent=d.avg_infer_ms+' ms';
  const u=d.uptime_s;document.getElementById('uptime').textContent=String(Math.floor(u/60)).padStart(2,'0')+':'+String(u%60).padStart(2,'0');
 });
}
setInterval(updateSys,1500);updateSys();load(0);
applyTheme();applyLang();
setInterval(()=>{const d=new Date();document.getElementById('footTime').textContent=d.toTimeString().slice(0,8);},1000);
</script></body></html>"""


@app.route("/")
def index():
    pages = (len(GALLERY) + PAGE_SIZE - 1) // PAGE_SIZE
    return render_template_string(HTML, npu=USE_NPU, pages=pages, thr=THRESHOLD, gal=len(GALLERY))


def build_item(path, truth, prob, ms):
    """构造前端卡片数据（缩略图 + 判定 + 耗时）。"""
    try:
        im = Image.open(path).convert("RGB")
        im.thumbnail((280, 180))
        buf = io.BytesIO()
        im.save(buf, format="JPEG")
        src = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception:
        src = ""
    ng = prob >= THRESHOLD
    return {"img": src, "p": float(prob), "pred": 1 if ng else 0,
            "label": "NG" if ng else "OK", "truth": truth,
            "thr": THRESHOLD,
            "time_ms": ms, "p_ok": float(1 - prob)}


@app.route("/page/<int:p>")
def page_api(p):
    start = p * PAGE_SIZE
    batch = GALLERY[start:start + PAGE_SIZE]
    images, metas = [], []
    for path, truth, cat in batch:
        try:
            images.append(Image.open(path).convert("RGB"))
            metas.append((path, truth))
        except Exception:
            continue
    if not images:
        return jsonify(items=[])
    probs, elapsed = predict_batch(images)
    per_ms = elapsed / len(images)
    return jsonify(items=[build_item(path, truth, prob, per_ms)
                          for (path, truth), prob in zip(metas, probs[:, 1])])


@app.route("/infer_one")
def infer_one_api():
    """单张重新推理：双击卡片时调用，返回该图的独立判定与单张耗时。"""
    try:
        pg = int(request.args.get("page", 0))
        pos = int(request.args.get("pos", 0))
    except (TypeError, ValueError):
        return jsonify(error="bad params"), 400
    idx = pg * PAGE_SIZE + pos
    if not (0 <= idx < len(GALLERY)):
        return jsonify(error="out of range"), 404
    path, truth, _cat = GALLERY[idx]
    try:
        im = Image.open(path).convert("RGB")
    except Exception as e:
        return jsonify(error=f"read failed: {e}"), 500
    probs, elapsed = predict_batch([im])
    item = build_item(path, truth, float(probs[0, 1]), elapsed)
    item["pos"] = pos
    item["file"] = Path(path).name
    return jsonify(item)


@app.route("/gallery/<name>")
def gallery_switch(name):
    """切换图库，返回新图集的页数。"""
    global GALLERY, ACTIVE
    if name not in GALLERIES or not GALLERIES[name]:
        return jsonify(error=f"unknown gallery: {name}"), 404
    ACTIVE = name
    GALLERY = GALLERIES[name]
    pages = (len(GALLERY) + PAGE_SIZE - 1) // PAGE_SIZE
    print(f"[app] switch gallery -> {name} ({len(GALLERY)} 张 / {pages} 页)")
    return jsonify(name=name, count=len(GALLERY), pages=pages)


@app.route("/logo")
def logo_api():
    from flask import send_file
    base = Path(__file__).resolve().parent
    png = base / "logo.png"
    if png.exists():
        return send_file(png, mimetype="image/png")
    jpg = base / "logo.jpg"
    if jpg.exists():
        return send_file(jpg, mimetype="image/jpeg")
    return "", 404


@app.route("/sysinfo")
def sysinfo_api():
    return jsonify(get_system_info())


@app.route("/runtime")
def runtime_api():
    """运行时环境：ONNX Runtime 与 NeuroPilot EP 的版本/生效状态、SoC 与系统信息。"""
    return jsonify(RUNTIME)


MODEL_INFO = {}


def build_model_info(model_path):
    """解析 ONNX 模型结构信息。"""
    global MODEL_INFO
    info = {"arch": "ResNet18", "params": "--", "layers": "--", "input": "1×3×224×224",
            "output": "1×2 (OK/NG)", "size": "--", "opset": "--", "nodes": "--",
            "version": "--", "trained": "--", "train_samples": "--", "val_auc": "--",
            "framework": "--", "dataset": "--", "company": "--", "default_thr": "--"}
    try:
        import onnx
        m = onnx.load(str(model_path), load_external_data=False)
        info["opset"] = str(m.opset_import[0].version)
        info["nodes"] = str(len(m.graph.node))
        info["layers"] = str(len(m.graph.node))
        # 参数量：外部数据模式下也统计 shape
        total = 0
        for init in m.graph.initializer:
            n = 1
            for dim in init.dims:
                n *= dim
            total += n
        info["params"] = f"{total/1e6:.2f} M"
        # 文件大小
        p = Path(model_path)
        size = p.stat().st_size if p.exists() else 0
        data = Path(str(model_path) + ".data")
        if data.exists():
            size += data.stat().st_size
        info["size"] = f"{size/1024/1024:.1f} MB"
        info["input"] = "1×3×224×224"
        info["output"] = "1×2 (OK/NG)"
        # 版本号：优先取 metadata，其次从文件名解析 _v<digits>
        meta = {kv.key: kv.value for kv in m.metadata_props}
        ver = meta.get("version") or re.search(r"_(v\d+)\.onnx$", p.name)
        info["version"] = meta.get("version") or (ver.group(1) if hasattr(ver, "group") else "--")
        info["trained"] = meta.get("trained", "--")
        info["train_samples"] = meta.get("train_samples", "--")
        info["val_auc"] = meta.get("val_auc", "--")
        info["framework"] = meta.get("framework", "--")
        info["dataset"] = meta.get("dataset", "--")
        info["company"] = meta.get("company", "--")
        info["default_thr"] = meta.get("default_threshold", "--")
    except Exception as e:
        print(f"[modelinfo] {e}")
    MODEL_INFO = info
    print(f"[modelinfo] {info}")


@app.route("/modelinfo")
def modelinfo_api():
    return jsonify(MODEL_INFO)


def main():
    global THRESHOLD
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="aoi_review_resnet18_mobiwire_v4.onnx")
    ap.add_argument("--threshold", type=float, default=THRESHOLD,
                    help="NG 概率判定阈值，越低漏检越少、误报越多")
    ap.add_argument("--ep", choices=["cpu", "neuropilot"], default="cpu")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--gallery", default="gallery.csv")
    args = ap.parse_args()
    THRESHOLD = args.threshold
    init_session(args.model, args.ep)
    build_model_info(args.model)
    load_gallery(args.gallery)
    load_unseen("unseen.csv")
    print(f"[app] threshold={THRESHOLD} (NG 概率 >= {THRESHOLD} 判为 NG)")
    print(f"[app] http://0.0.0.0:{args.port}")
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == "__main__":
    main()
