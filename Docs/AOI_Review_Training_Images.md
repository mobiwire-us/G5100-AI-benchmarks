# AOI Review — Training Image Archive

The archive `Rawdata/AOI_Review_train_images.tar.xz` contains the labelled component crops used to
train the ResNet18 OK/NG classifier shipped in [`../AOIReview_WebDemo/`](../AOIReview_WebDemo/).

## Download and Extract

```bash
cd Rawdata
tar xJf AOI_Review_train_images.tar.xz
```

Extracts to `AOI_Review_train_images/` (about 49 MB on disk, 26 MB compressed).

## Contents

| Label | Capacitor | Resistor | Subtotal |
| --- | --- | --- | --- |
| NG (`1`) | 2068 | 716 | 2784 |
| OK (`0`) | 4401 | 1418 | 5819 |
| **Total** | **6469** | **2134** | **8603** |

```text
AOI_Review_train_images/
├── NG/
│   ├── capacitor/*.jpg     # confirmed defects
│   └── resistor/*.jpg
└── OK/
    ├── capacitor/*.jpg     # confirmed good units
    └── resistor/*.jpg
```

The label is determined by the parent directory: `NG/` = defect, `OK/` = no defect. File names
carry no label information.

## File Naming

```text
13537_4_65_1R620.jpg
  │    │  │   └── component name / designator
  │    │  └────── component index on the board
  │    └───────── sub-board index
  └────────────── board id  (db_board_id)
```

The first numeric field is the **board id**. All crops from one physical PCB share it, so it is the
grouping key for train/validation splits — see *Splitting* below.

## Origin

Source images were captured by an SMT AOI machine and cropped per component. The raw pool was
172,578 crops reported NG-then-passed and 10,510 reported NG (`images/OK` and `images/NG` in the
source dataset). Folder labels in the raw pool are not trustworthy: AOI generates both false calls
(defect reported, unit actually fine) and missed calls.

This archive therefore contains only crops with a human decision:

1. **Manual labelling rounds** — a stratified sample of the NG folder and a scan of the OK folder,
   each reviewed on a web page and marked `真NG` or `误判`.
2. **High-confidence expansion** — unseen board ids were pushed through the V3 model; crops scoring
   NG probability > 0.9 (from the NG folder) and < 0.4 (from the OK folder) were added.
3. **Final manual pass** — a reviewer moved mislabelled crops between folders, correcting 54 items
   (NG → OK). No file was renamed.

No CSV or JSON verdict field from the AOI database was used; labels come from human review only.

## Splitting

Split by **board id**, not by image — otherwise crops of the same PCB land on both sides and the
validation score is inflated. The reference split used for V3 held out 20% of board ids
(`random.Random(42)` over the sorted board list), which covered 614 boards and 896 images.

Reuse that same board-id set if you want metrics comparable to the published model; reshuffle for a
fully fresh evaluation, at the cost of comparability.

## Relation to the Model

| Item | Value |
| --- | --- |
| Architecture | ResNet18, 2-class head |
| Input | Resize 256 → CenterCrop 224, ImageNet normalization |
| Output | `1×2` logits (OK / NG) |
| Weights | [`../AOIReview_WebDemo/model.onnx`](../AOIReview_WebDemo/model.onnx) + `.data` |

Indicative scores on a held-out board split: AUC 0.9837, precision 0.9218, recall 0.9344, F1 0.9281.
These are internal numbers on the same distribution, not an independent benchmark.

## Caveats

- Images are small crops (57×113 to 561×238 px, 1.5–5 KB each). Very small packages (C0201) are the
  weakest class.
- NG samples expanded by model confidence (step 2 above) are not individually verified. A fraction
  may still be AOI false calls.
- Class balance here (2784 / 5819) is not the balance of the production stream; reweight if you
  retrain.

## Related

- [`../AOIReview_WebDemo/README.md`](../AOIReview_WebDemo/README.md) — demo application
- [`../AOIReview_Genio720_Deploy/README.md`](../AOIReview_Genio720_Deploy/README.md) — NPU deployment
