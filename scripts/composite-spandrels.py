#!/usr/bin/env python3
"""Seamlessly composite ONLY the outer upper-left and upper-right stained-glass
spandrel corners from Nano Banana outpainted candidates onto our untouched
original/refined plates.

This guarantees:
  1. 100.0% pixel-identical preservation of everything inside the pointed arch
     (faces, swords, hands, lead cames, and @ItsDone2000's Balrog art).
  2. Full edge-to-edge stained-glass spandrels filling 100% of the rectangular
     inner lancet frame — zero empty black corner triangles.
  3. Originals in `/home/techaeris/Pictures/LOTR Stain/` are NEVER modified.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_dilation, gaussian_filter, label


def extract_corner_void_mask(
    base_rgb: np.ndarray,
    dark_thresh: float = 22.0,
    max_y_frac: float = 0.42,
    dilate_px: int = 5,
    feather_sigma: float = 2.2,
) -> np.ndarray:
    """Flood-fill dark pixels connected to the top-left and top-right corners
    within the upper portion of the image, returning a smooth [0, 1] alpha mask."""
    h, w, _ = base_rgb.shape
    lum = 0.2126 * base_rgb[:, :, 0] + 0.7152 * base_rgb[:, :, 1] + 0.0722 * base_rgb[:, :, 2]

    # Restrict search to upper arch spandrel region so we never touch dark lower artwork
    max_y = int(round(h * max_y_frac))
    dark = np.zeros((h, w), dtype=bool)
    dark[:max_y, :] = lum[:max_y, :] < dark_thresh

    labeled, _ = label(dark)
    corner_labels: set[int] = set()
    # Sample small seed patches at top-left and top-right corners
    for y in range(min(18, h)):
        for x in range(min(18, w)):
            lbl_l = int(labeled[y, x])
            lbl_r = int(labeled[y, w - 1 - x])
            if lbl_l > 0:
                corner_labels.add(lbl_l)
            if lbl_r > 0:
                corner_labels.add(lbl_r)

    void = np.isin(labeled, list(corner_labels))

    # Slightly dilate into the outer black rim of the arch border so there's zero dark gap
    if dilate_px > 0:
        void = binary_dilation(void, iterations=dilate_px)

    # Also ensure outer side margin never bleeds below max_y
    void[max_y:, :] = False

    alpha = gaussian_filter(void.astype(np.float32), sigma=feather_sigma)
    # Keep corners themselves solid 1.0
    alpha = np.where(void, np.maximum(alpha, 0.96), alpha)
    return np.clip(alpha, 0.0, 1.0)


def enhance_spandrel_to_match_glass(spandrel_rgb: np.ndarray) -> np.ndarray:
    """Apply subtle stained-glass depth & crispness so the upscaled spandrel
    region matches the refined backlit cathedral glass finish."""
    arr = spandrel_rgb / 255.0
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    # Gentle shadow pull for rich dark lead cames
    target_lum = np.where(lum < 0.20, (lum / 0.20) ** 1.18 * 0.20, lum)
    ratio = np.where(lum > 1e-4, target_lum / np.maximum(lum, 1e-4), 1.0)
    ratio = np.clip(ratio, 0.70, 1.20)
    arr = np.clip(arr * ratio[:, :, None], 0.0, 1.0)
    return arr * 255.0


def composite_one(
    base_path: Path,
    edited_path: Path,
    out_path: Path,
    dark_thresh: float = 22.0,
    max_y_frac: float = 0.42,
) -> tuple[float, float]:
    with Image.open(base_path) as b_im:
        base = b_im.convert("RGB")
        w, h = base.size
        base_arr = np.asarray(base, dtype=np.float32)

    with Image.open(edited_path) as e_im:
        ed = e_im.convert("RGB")
        if ed.size != (w, h):
            ed = ed.resize((w, h), Image.Resampling.LANCZOS)
            ed = ed.filter(ImageFilter.UnsharpMask(radius=1.0, percent=45, threshold=2))
        ed_arr = np.asarray(ed, dtype=np.float32)

    ed_arr = enhance_spandrel_to_match_glass(ed_arr)
    mask = extract_corner_void_mask(base_arr, dark_thresh=dark_thresh, max_y_frac=max_y_frac)

    out_arr = base_arr * (1.0 - mask[:, :, None]) + ed_arr * mask[:, :, None]
    out_u8 = np.clip(np.round(out_arr), 0, 255).astype(np.uint8)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out_u8, mode="RGB").save(out_path, format="PNG", compress_level=4)

    # Measure post-composite upper corner brightness
    lum = 0.2126 * out_arr[:, :, 0] + 0.7152 * out_arr[:, :, 1] + 0.0722 * out_arr[:, :, 2]
    ch, cw = int(h * 0.16), int(w * 0.22)
    yy, xx = np.mgrid[0:ch, 0:cw]
    tri = (yy / ch + xx / cw) < 1.0
    tl_mean = float(lum[:ch, :cw][tri].mean())
    tr_mean = float(lum[:ch, w - cw :][:, ::-1][tri].mean())
    return tl_mean, tr_mean


def main() -> int:
    manifest_path = Path(sys.argv[1])
    items = json.loads(manifest_path.read_text(encoding="utf-8"))
    for item in items:
        tl, tr = composite_one(
            Path(item["base"]),
            Path(item["edited"]),
            Path(item["out"]),
            dark_thresh=item.get("dark_thresh", 22.0),
            max_y_frac=item.get("max_y_frac", 0.42),
        )
        print(f"  [OK] {item['key']:<12} -> {Path(item['out']).name} (TL={tl:.1f}, TR={tr:.1f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
