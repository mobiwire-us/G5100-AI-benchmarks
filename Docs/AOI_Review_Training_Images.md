# AOI Review — Training Image Archive

The archive `../Rawdata/AOI_Review_train_images.tar.xz` contains the labelled component crops used to
train the ResNet18 OK/NG classifier shipped in [`../AOI_Review/AOIReview_WebDemo/`](../AOI_Review/AOIReview_WebDemo/).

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
2. **High-confidence pre-selection** — unseen board ids were pushed through the V3 model to nominate
   candidates (NG probability > 0.9 from the NG folder, < 0.4 from the OK folder). These were then
   reviewed by hand like any other candidate; the model score only reduced what needed looking at.
3. **Final manual pass** — a reviewer moved mislabelled crops between folders, correcting 54 items
   (NG → OK). No file was renamed.

No CSV or JSON verdict field from the AOI database was used; labels come from human review only.

**Every one of the 8603 crops carries a human decision.** The archive is not a mix of verified and
model-inferred labels.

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
| Weights | [`../AOI_Review/AOIReview_WebDemo/aoi_review_resnet18_mobiwire_v4.onnx`](../AOI_Review/AOIReview_WebDemo/aoi_review_resnet18_mobiwire_v4.onnx) (single file) |

Indicative scores on a held-out board split: AUC 0.9837, precision 0.9218, recall 0.9344, F1 0.9281.
These are internal numbers on the same distribution, not an independent benchmark.

## Caveats

- Images are small crops (57×113 to 561×238 px, 1.5–5 KB each). Very small packages (C0201) are the
  weakest class: the defects are a few pixels wide and easily lost.
- Labels are binary (defect / no defect). The archive does not record defect type, so it cannot train
  a classifier that distinguishes misalignment, flipped parts, missing parts or solder bridges.
- Class balance here (2784 / 5819) is not the balance of the production stream; reweight if you
  retrain.
- An AOI re-judge model sees only the component crop. Anything outside the crop — neighbouring
  parts, board-level context — is invisible to it; keep the existing AOI rules for those cases.

## Related

- [`../AOI_Review/AOIReview_WebDemo/README.md`](../AOI_Review/AOIReview_WebDemo/README.md) — demo application
- [`../AOI_Review/AOIReview_Genio720_Deploy/README.md`](../AOI_Review/AOIReview_Genio720_Deploy/README.md) — NPU deployment
