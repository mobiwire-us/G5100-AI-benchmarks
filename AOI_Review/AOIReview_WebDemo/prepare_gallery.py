"""重新打包 gallery：提高 NG 占比（目标约 50%），全部为人工确认过的样本。

来源：
  - verify_full.csv 的 val 集（62 NG / 300 OK，平衡取）
  - hidden_ng_review.csv 复核确认的真NG（1761 张）
"""
import os
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE.parent / "output"
GALLERY_DIR = BASE / "gallery_images"
OUT_CSV = BASE / "gallery.csv"
SEED = 42


def main():
    # 清空旧 gallery
    if GALLERY_DIR.exists():
        shutil.rmtree(GALLERY_DIR)
    GALLERY_DIR.mkdir(parents=True)

    val = pd.read_csv(OUT_DIR / "verify_full.csv", encoding="utf-8-sig")
    review = pd.read_csv(OUT_DIR / "hidden_ng_review.csv", encoding="utf-8-sig")
    review_ng = review[review["human_label"] == "真NG"]["image_path"].tolist()

    val_ng = val[val["is_true_ng"] == 1]["image_path"].tolist()
    val_ok = val[val["is_true_ng"] == 0]["image_path"].tolist()

    rng = np.random.RandomState(SEED)
    # 目标：约 50% NG。NG 来源 = val 62 + 复核确认 300，OK 来源 = val 300 + 补足
    ng_paths = list(val_ng) + list(rng.choice(review_ng, size=min(300, len(review_ng)), replace=False))
    ok_paths = list(rng.choice(val_ok, size=min(len(val_ok), 300), replace=False))
    # OK 不够时从 scan_ok 补（排除复核过的）
    if len(ok_paths) < len(ng_paths):
        ok_all = pd.read_csv(OUT_DIR / "scan_ok.csv", encoding="utf-8-sig")
        reviewed = set(review["image_path"])
        pool = ok_all[~ok_all["image_path"].isin(reviewed)]["image_path"].tolist()
        need = len(ng_paths) - len(ok_paths)
        ok_paths += list(rng.choice(pool, size=min(need, len(pool)), replace=False))

    rows = []
    for label, paths in ((1, ng_paths), (0, ok_paths)):
        cat_dir = "NG" if label == 1 else "OK"
        for src in paths:
            src = Path(src)
            if not src.exists():
                continue
            dst_dir = GALLERY_DIR / cat_dir
            dst_dir.mkdir(exist_ok=True)
            dst = dst_dir / src.name
            if not dst.exists():
                try:
                    os.link(src, dst)
                except OSError:
                    shutil.copy2(src, dst)
            rows.append({
                "image_path": str(dst.relative_to(BASE)),
                "category": "capacitor" if "capacitor" in str(src) else "resistor",
                "is_true_ng": label,
            })

    df = pd.DataFrame(rows)
    # 打散，避免连续同标签
    df = df.sample(frac=1, random_state=SEED).reset_index(drop=True)
    df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    n_ng = int((df.is_true_ng == 1).sum())
    print(f"[gallery] 总数 {len(df)} NG {n_ng} OK {len(df)-n_ng} NG占比 {n_ng/len(df)*100:.1f}%")
    print(f"[gallery] {OUT_CSV}")


if __name__ == "__main__":
    main()
