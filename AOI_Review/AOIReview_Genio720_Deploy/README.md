# AOI Review on Genio 720 — Deployment

Board-side deployment bundle for the AOI Review demo on MediaTek Genio 720. It ships the execution
provider, a copy of the application entry point and a self-check script; model weights and gallery
images stay in [`../AOIReview_WebDemo/`](../AOIReview_WebDemo/) so they are stored once.

## Contents

| File | Description |
| --- | --- |
| `app.py` | Application entry point, identical to `../AOIReview_WebDemo/app.py` |
| `lib/libonnxruntime_providers_neuropilot.so` | NeuroPilot execution provider (aarch64) |
| `lib/libneuron_op_capability.so` | Neuron opset capability library, required by the EP |
| `packages/onnxruntime-ep-neuropilot-v0.4.0-linux-aarch64.tar.gz` | Upstream release, for traceability |
| `packages/libneuron-op-capability-v0.4.0-linux-aarch64.tar.gz` | Upstream release, for traceability |
| `verify_npu.py` | Board-side self-check: EP registration and NPU inference |

The two libraries are the exact contents of the v0.4.0 release archives, unpacked and committed so
the board can be provisioned without network access.

`app.py` here is a deployment convenience copy. [`../AOIReview_WebDemo/app.py`](../AOIReview_WebDemo/app.py)
is the single source of truth — after changing that file, refresh this copy:

```bash
cp ../AOIReview_WebDemo/app.py .
```

## Execution Provider Version

| Item | Value |
| --- | --- |
| EP version | v0.4.0 |
| Architecture | `linux-aarch64` |
| Upstream | <https://github.com/onnxruntime/onnxruntime-ep-neuropilot/releases/tag/v0.4.0> |

Changes in v0.4.0 that matter for this deployment:

- EP registration now **fails** when the Neuron runtime is missing instead of silently degrading
- Additional ViT depth model support
- Float16 builder op support
- Fixed EPContext memory use and loading

## Prerequisites

1. Genio 720 board with the Neuron runtime installed (`libneuronrt`, `/usr/lib/libneuron*`).
2. Python 3.9+ with `onnxruntime` 1.20 or newer.
3. `onnxruntime` Python package — the EP is a plugin, the base wheel must match the ONNX Runtime
   ABI (1.20+ works with this EP build).

```bash
python3 -c "import onnxruntime as ort; print(ort.__version__)"
```

## Board Layout

Deploy to `/opt/aoi-review` and keep the relative structure intact — `app.py` resolves
`gallery.csv` and `gallery_images/` relative to its own directory.

```
/opt/aoi-review/
├── app.py                          # from this directory (identical to AOIReview_WebDemo/app.py)
├── gallery.csv                     # from AOIReview_WebDemo/
├── gallery_images/                 # from AOIReview_WebDemo/gallery_images/
│   ├── OK/
│   └── NG/
├── aoi_review_resnet18_mobiwire_v4.onnx   # from AOIReview_WebDemo/ (single file)
├── logo.png                        # from AOIReview_WebDemo/
└── lib/                            # from AOIReview_Genio720_Deploy/lib/
    ├── libonnxruntime_providers_neuropilot.so
    └── libneuron_op_capability.so
```

`app.py` looks for the EP at `<app_dir>/lib/libonnxruntime_providers_neuropilot.so`, so the two
libraries **must** be placed in that exact `lib/` subdirectory. The EP loads
`libneuron_op_capability.so` from the same directory.

## Image Deployment

Images are not stored twice. Assemble the board directory from both directories:

```bash
# from a repo checkout, on the host
ssh root@<board-ip> 'mkdir -p /opt/aoi-review'
scp AOIReview_Genio720_Deploy/app.py root@<board-ip>:/opt/aoi-review/
scp -r AOIReview_Genio720_Deploy/lib root@<board-ip>:/opt/aoi-review/
scp AOIReview_WebDemo/gallery.csv AOIReview_WebDemo/aoi_review_resnet18_mobiwire_v4.onnx \
    AOIReview_WebDemo/logo.png root@<board-ip>:/opt/aoi-review/
scp -r AOIReview_WebDemo/gallery_images root@<board-ip>:/opt/aoi-review/
```

`gallery.csv` contains relative paths (`gallery_images/OK/xxx.jpg`), so as long as
`/opt/aoi-review/gallery_images/` exists next to `app.py` the gallery loads with no code change.
To serve a different image set, replace `gallery_images/` and `gallery.csv` together and keep the
same relative paths.

## Install and Verify

```bash
cd /opt/aoi-review

# 1. self-check: EP registration + one forward pass
python3 verify_npu.py

# 2. run the demo with NPU, falling back to CPU if the EP fails
python3 app.py --port 8080 --ep neuropilot
```

`verify_npu.py` prints whether the NeuroPilot provider was registered, which providers the session
actually uses, and the output shape of a single batch. If registration fails it prints the reason
and exits non-zero.

## What the Demo Reports On-Device

The right-hand panel of the demo surfaces the deployment state, so a board can be validated from a
browser without a shell. Source: `GET /runtime`.

| Field | Where it comes from |
| --- | --- |
| ONNX Runtime | `onnxruntime.__version__` |
| NeuroPilot EP | registered / not registered, plus the version label |
| Providers | `InferenceSession.get_providers()` — the providers actually in use |
| Neuron Runtime | probes `libneuron*.so` via `ctypes.CDLL` |
| SoC | `/proc/device-tree/model`, falling back to `/proc/cpuinfo` |
| Arch / OS | `platform.machine()`, `platform.system()` + `platform.release()` |

On a correctly provisioned board the panel reads `NeuroPilot v0.4.0 · registered`,
`['NeuroPilot', 'CPUExecutionProvider']`, `Neuron Runtime: installed`, and the SoC string from the
device tree. If the EP fell back to CPU, the EP row shows `not registered` in muted grey and the
Providers row shows only `CPUExecutionProvider`.

The EP version label defaults to `v0.4.0` and can be overridden without touching code:

```bash
AOI_EP_VERSION=v0.3.1 python3 app.py --port 8080 --ep neuropilot

# decision threshold: default 0.2 favours recall over precision
python3 app.py --port 8080 --ep neuropilot --threshold 0.2
```

### Single-image re-inference

Double-clicking a gallery image calls `GET /infer_one?page=<p>&pos=<i>`, which re-reads that one
crop from disk and runs a separate inference. The refreshed card is marked `1x` and shows the
single-image latency, which is typically 2–3× the per-image cost of the batch of 9 — the fixed
forward-pass overhead is no longer amortised. Useful when a viewer asks whether a specific verdict
is stable.

## Running as a Service

```ini
# /etc/systemd/system/aoi-review.service
[Unit]
Description=AOI Review Web Demo
After=network.target

[Service]
Type=simple
WorkingDirectory=/opt/aoi-review
ExecStart=/usr/bin/python3 app.py --port 8080 --ep neuropilot
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now aoi-review
```

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `[app] NeuroPilot EP 注册失败，回退 CPU` | Neuron runtime missing, or EP libraries not in `lib/` | Install the Neuron runtime, verify `lib/` contents |
| `libneuron_op_capability.so could not be loaded` | Capability library missing beside the EP | Copy both files from `lib/` |
| `npu=False` in the app log | EP registered but session rejected it | Check that the model ops are supported by the NPU |
| `InvalidProtobuf` / opset errors | External-data model split across directories | The shipped model is single-file; if you re-export with external data, keep the `.data` beside the `.onnx` |

The EP is strict about ABI: on a mismatch, registration fails rather than degrading, which is why
the app wraps registration in a try/except and reports the effective providers.

## Version History

| EP version | Date | Notes |
| --- | --- | --- |
| v0.4.0 | 2026-12-01 | Current. Fails fast on missing runtime, ViT depth support, FP16 builder |
| v0.3.1 | 2026-11-16 | |
| v0.3.0 | 2026-11-03 | Previously deployed |
