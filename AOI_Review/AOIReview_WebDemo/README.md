# AOI Review Web Demo

A real-time SMT AOI (Automated Optical Inspection) review web demo running on MediaTek Genio 720.
A ResNet18 classifier re-judges component crops reported as NG by the AOI machine, separating
true defects from false calls. The web UI shows a 9-up image grid with live inference results,
classification statistics, and Genio 720 platform telemetry.

## Contents

| File | Description |
| --- | --- |
| `app.py` | Flask application: inference, web UI, platform telemetry |
| `aoi_review_resnet18_mobiwire_v4.onnx` | ResNet18, opset 18, single file with embedded weights (43 MB) |
| `gallery.csv` | Gallery index: `image_path,category,is_true_ng` |
| `gallery_images/` | Component crop images, 723 files (361 OK / 362 NG) |
| `unseen_images/` | 1000 crops that never entered training and come from unseen board ids |
| `unseen.csv` | Index for the unseen set; `is_true_ng = -1` because it carries no label |
| `logo.png` | UI logo |
| `prepare_gallery.py` | Rebuilds `gallery.csv` + `gallery_images/` from source datasets (optional, not needed to run) |

Gallery breakdown: 544 capacitor, 179 resistor. `is_true_ng=1` means the crop is a confirmed
defect; `is_true_ng=0` means it is a confirmed false call.

## Requirements

- Python 3.9+
- `flask`, `numpy`, `pillow`, `onnxruntime`
- For NPU inference: `onnxruntime` 1.20+ and the NeuroPilot execution provider, see
  [`../AOIReview_Genio720_Deploy/`](../AOIReview_Genio720_Deploy/)

```bash
pip install flask numpy pillow onnxruntime
```

## Quick Start (CPU)

The app resolves all paths relative to the directory containing `app.py`, so run it from there:

```bash
cd AOIReview_WebDemo
python3 app.py --port 8080
```

Open <http://localhost:8080>.

## Run on Genio 720 (NPU)

Copy the execution provider libraries next to the app first, then start with `--ep neuropilot`:

```bash
cd /opt/aoi-review
python3 app.py --port 8080 --ep neuropilot
```

If the NeuroPilot EP cannot be registered (for example the Neuron runtime is missing on the board),
the app logs the reason and falls back to CPU automatically. Check the console output:

```
[app] NeuroPilot EP 注册失败，回退 CPU: ...
[app] providers=['CPUExecutionProvider'] npu=False
```

With the NPU active you will see `npu=True` and the UI reports `NeuroPilot NPU` as the execution provider.

## Image Layout

Images are indexed by `gallery.csv` and resolved **relative to the directory containing `app.py`**:

```
AOIReview_WebDemo/
├── app.py
├── gallery.csv
└── gallery_images/
    ├── OK/    361 files   -> is_true_ng=0
    └── NG/    362 files   -> is_true_ng=1
```

Each row in `gallery.csv` stores a relative path such as `gallery_images/NG/261016_4_522_2R5516.jpg`.
To relocate the dataset, move `gallery_images/` together with `app.py` and `gallery.csv` — no code change
is required as long as the relative layout is preserved. On Genio 720 the recommended location is
`/opt/aoi-review/`; see the deploy guide for the full board-side layout.

File naming follows the source AOI machine:
`{db_board_id}_{sub_board_id}_{component_id}_{component_name}.jpg`.

## Command Line Options

| Option | Default | Description |
| --- | --- | --- |
| `--model` | `aoi_review_resnet18_mobiwire_v4.onnx` | Path to the ONNX model |
| `--threshold` | `0.2` | NG probability cutoff; lower means fewer missed defects and more false calls |
| `--ep` | `cpu` | Execution provider: `cpu` or `neuropilot` |
| `--host` | `0.0.0.0` | Bind address |
| `--port` | `8080` | HTTP port |
| `--gallery` | `gallery.csv` | Gallery index CSV |

## Model Specification

| Item | Value |
| --- | --- |
| Architecture | ResNet18 |
| Input | `input`, float32, `1×3×224×224`, ImageNet normalization |
| Output | `output`, float32, `1×2` (OK / NG logits) |
| Preprocessing | Resize shorter side to 256, center crop 224 |

## UI Features

- 9-up gallery grid with per-image verdict and confidence
- Gallery selector switches between the 723 labelled crops and the 1000 unlabelled ones; unlabelled
  cards show `未标注 / Unlabelled` and are excluded from the agreement rate
- **Double-click an image to re-infer it on its own** — the card is refreshed, marked `1x`, and shows
  the single-image latency (typically 2–3× the per-image cost of a batch of 9)
- Page-level statistics: NG / OK counts, agreement rate, defect type
- Decision threshold is configurable (`--threshold`, default `0.2`) and shown in the AI panel
- Runtime panel: ONNX Runtime version, EP registration state and version, the provider list actually
  in use, Neuron runtime presence, SoC, architecture and OS
- The model panel has two inner tabs (Version & Metrics / Structure). The metrics tab reads version,
  training date, sample count, validation AUC, default threshold and framework from the ONNX
  `metadata_props`
- Live platform panel: CPU usage and frequency, chip temperature, memory, uptime, inference count
- Keyboard navigation: `←` / `→` to flip pages
- Auto-play with configurable interval
- Dark / light theme toggle, Chinese / English toggle
