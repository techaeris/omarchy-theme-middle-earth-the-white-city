#!/usr/bin/env python3
"""Photorealistic backlit cathedral stained-glass refinement pass for Techaeris's
21 non-`itsdone2000_` LOTR stained-glass artworks.

Benchmarked against @ItsDone2000's 6 photorealistic pieces (`itsdone2000_1..6.jpg`,
which are NEVER modified or refined).

Saves refined high-resolution PNG intermediates to a local working folder
(`work/refined/`) and NEVER touches `/home/techaeris/Pictures/LOTR Stain/`.

Run with:
  uv run --with pillow --with numpy --with scipy python3 scripts/refine-stained-glass.py
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, grey_erosion, map_coordinates


def make_smooth_noise(
    h: int,
    w: int,
    grid_h: int,
    grid_w: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Generate smooth bicubic-upsampled value noise in [-1, 1]."""
    small = rng.normal(0.0, 1.0, (grid_h, grid_w)).astype(np.float32)
    small = np.clip((small * 0.25 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    img = Image.fromarray(small, mode="L").resize((w, h), Image.Resampling.BICUBIC)
    arr = (np.asarray(img, dtype=np.float32) / 255.0 - 0.5) * 2.0
    return arr


def rgb_to_hsv_np(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    v = maxc
    deltac = maxc - minc
    s = np.where(maxc > 1e-6, deltac / np.maximum(maxc, 1e-6), 0.0)

    h = np.zeros_like(maxc)
    mask = deltac > 1e-6
    rm = mask & (maxc == r)
    gm = mask & (maxc == g) & (~rm)
    bm = mask & (~rm) & (~gm)
    h[rm] = ((g[rm] - b[rm]) / deltac[rm]) % 6.0
    h[gm] = ((b[gm] - r[gm]) / deltac[gm]) + 2.0
    h[bm] = ((r[bm] - g[bm]) / deltac[bm]) + 4.0
    h = (h / 6.0) % 1.0
    return h, s, v


def hsv_to_rgb_np(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    h6 = (h % 1.0) * 6.0
    i = np.floor(h6).astype(np.int32)
    f = h6 - i
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    i = i % 6

    out = np.zeros((*h.shape, 3), dtype=np.float32)
    for idx, (c0, c1, c2) in enumerate([
        (v, t, p),
        (q, v, p),
        (p, v, t),
        (p, q, v),
        (t, p, v),
        (v, p, q),
    ]):
        m = i == idx
        out[m, 0] = c0[m]
        out[m, 1] = c1[m]
        out[m, 2] = c2[m]
    return out


def refine_stained_glass(src_path: Path, out_path: Path, scale: float = 1.5) -> None:
    seed = int(hashlib.sha256(src_path.name.encode("utf-8")).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)

    with Image.open(src_path) as im:
        rgb_im = im.convert("RGB")
        w0, h0 = rgb_im.size
        w = int(round(w0 * scale))
        h = int(round(h0 * scale))
        up = rgb_im.resize((w, h), Image.Resampling.LANCZOS)
        # Subtle crispness lift before optical passes
        up = up.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55, threshold=2))

    arr = np.asarray(up, dtype=np.float32) / 255.0

    # 1. Compute luminance and glass-region mask (exclude outer pure-black void)
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    lum_broad = gaussian_filter(lum, sigma=9.0)
    # Soft mask: 0 in pure black outer arch void, 1 inside illuminated window area
    window_mask = np.clip((lum_broad - 0.018) / 0.055, 0.0, 1.0)
    # Glass-pane mask: excludes deep dark lead lines themselves
    pane_mask = window_mask * np.clip((lum - 0.07) / 0.14, 0.0, 1.0)

    # 2. Subtle antique cathedral glass refraction ripples (warp only inside glass panes)
    # Hand-blown cathedral glass has gentle undulating horizontal/diagonal reamy ripples
    rip_x = (
        make_smooth_noise(h, w, 28, 16, rng) * 0.55
        + make_smooth_noise(h, w, 84, 48, rng) * 0.45
    )
    rip_y = (
        make_smooth_noise(h, w, 24, 18, rng) * 0.60
        + make_smooth_noise(h, w, 72, 54, rng) * 0.40
    )
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warp_amp = 0.85 * pane_mask
    wx = np.clip(xx + rip_x * warp_amp, 0, w - 1)
    wy = np.clip(yy + rip_y * warp_amp, 0, h - 1)
    warped = np.empty_like(arr)
    for ch in range(3):
        warped[:, :, ch] = map_coordinates(arr[:, :, ch], [wy, wx], order=1, mode="nearest")
    arr = warped

    # Recompute luminance on warped image
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]

    # 3. Organic lead-came & solder joint reinforcement
    # Detect dark linear seams bordered by brighter glass panes
    local_bright = gaussian_filter(lum, sigma=4.5)
    dark_valley = np.clip((local_bright - lum) * 3.2, 0.0, 1.0)
    is_dark_seam = np.clip((0.26 - lum) / 0.18, 0.0, 1.0) * dark_valley * window_mask
    # Slightly thicken organic lead lines using morphological erosion on luminance
    eroded_lum = grey_erosion(lum, size=(3, 3))
    thick_seam = np.clip((0.16 - eroded_lum) / 0.12, 0.0, 1.0) * window_mask * dark_valley
    lead_mask = np.clip(np.maximum(is_dark_seam, thick_seam * 0.68), 0.0, 1.0)

    # Subtle directional metallic solder highlight along upper-left edge of thick lead cames
    lead_smooth = gaussian_filter(lead_mask, sigma=0.9)
    dy = np.gradient(lead_smooth, axis=0)
    dx = np.gradient(lead_smooth, axis=1)
    solder_bevel = np.clip((dx + dy) * 1.4, 0.0, 1.0) * lead_mask * np.clip(local_bright * 1.8, 0.0, 1.0)

    # Darken lead cames toward deep oxidized lead (#050608) while preserving organic texture
    lead_darken = 1.0 - lead_mask * 0.58
    arr = arr * lead_darken[:, :, None]
    # Add tiny cool pewter solder glint along lead ridge
    solder_tint = np.array([0.11, 0.13, 0.16], dtype=np.float32)
    arr = np.clip(arr + solder_bevel[:, :, None] * solder_tint[None, None, :], 0.0, 1.0)

    # 4. Jewel-tone saturation & backlit glass translucency curve
    # Deepen shadows to match @ItsDone2000's rich obsidian contrast, open backlit mid-highs
    lum_cur = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    # Piecewise smooth backlit S-curve: crush mud below 0.12, enrich mid-highlights
    shadow_pull = np.where(lum_cur < 0.22, (lum_cur / 0.22) ** 1.24 * 0.22, lum_cur)
    # Gentle highlight lift for backlit glow
    target_lum = np.clip(
        shadow_pull * 0.94 + (shadow_pull ** 0.86) * 0.10,
        0.0,
        1.0,
    )
    lum_ratio = np.where(lum_cur > 1e-4, target_lum / np.maximum(lum_cur, 1e-4), 1.0)
    lum_ratio = np.clip(lum_ratio, 0.60, 1.38)
    arr = np.clip(arr * lum_ratio[:, :, None], 0.0, 1.0)

    # Selective jewel-tone chroma boost (protecting skin tones and pure whites/blacks)
    hue, sat, val = rgb_to_hsv_np(arr)
    # Skin-tone protection mask: warm hues around 0.025..0.115 (9°..41°) with moderate sat
    skin_hue = np.exp(-((hue - 0.068) / 0.036) ** 2)
    skin_sat = np.clip((0.68 - sat) / 0.35, 0.0, 1.0) * np.clip((sat - 0.12) / 0.15, 0.0, 1.0)
    skin_val = np.clip((val - 0.22) / 0.25, 0.0, 1.0)
    skin_protect = np.clip(skin_hue * skin_sat * skin_val, 0.0, 0.85)

    jewel_boost = 1.0 + (0.20 * (1.0 - skin_protect) * np.clip((val - 0.08) / 0.20, 0.0, 1.0))
    sat = np.clip(sat * jewel_boost, 0.0, 1.0)
    arr = hsv_to_rgb_np(hue, sat, val)

    # 5. Authentic cathedral glass imperfections (ripples, seeded bubbles, uneven transmission)
    # a) Hand-blown glass thickness ripple (subtle luminance & color-density variation)
    glass_grain = (
        make_smooth_noise(h, w, 40, 24, rng) * 0.45
        + make_smooth_noise(h, w, 140, 84, rng) * 0.35
        + make_smooth_noise(h, w, 340, 200, rng) * 0.20
    )
    # b) Uneven cathedral light transmission (broad sun/moonbeam cloudiness + radial backlit center)
    uneven_light = make_smooth_noise(h, w, 7, 5, rng)
    yn = (yy - h * 0.44) / (h * 0.56)
    xn = (xx - w * 0.50) / (w * 0.58)
    radial_backlight = np.exp(-(xn * xn * 0.65 + yn * yn * 0.55))  # brighter central backlight
    transmission = 1.0 + pane_mask * (
        glass_grain * 0.055
        + uneven_light * 0.075
        + (radial_backlight - 0.62) * 0.14
    )
    arr = np.clip(arr * transmission[:, :, None], 0.0, 1.0)

    # c) Fine seeded air bubbles (tiny sparkling & dark micro-inclusions inside bright glass panes)
    bright_glass = pane_mask * np.clip((val - 0.22) / 0.35, 0.0, 1.0) * (1.0 - lead_mask)
    raw_seeds = rng.random((h, w), dtype=np.float32)
    bright_bubbles = (raw_seeds > 0.9987).astype(np.float32)
    dark_bubbles = (raw_seeds < 0.0010).astype(np.float32)
    bright_bubbles = gaussian_filter(bright_bubbles, sigma=0.75) * 2.4 * bright_glass
    dark_bubbles = gaussian_filter(dark_bubbles, sigma=0.65) * 1.4 * bright_glass
    arr = np.clip(arr * (1.0 - dark_bubbles[:, :, None] * 0.35) + bright_bubbles[:, :, None] * 0.22, 0.0, 1.0)

    # 6. Backlit glass halation / chromatic bloom (bright panes softly glow across adjacent lead edges)
    lum_post = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    glow_weight = np.clip((lum_post - 0.50) / 0.50, 0.0, 1.0) ** 1.55
    glow_src = arr * glow_weight[:, :, None]
    bloom_tight = np.stack([gaussian_filter(glow_src[:, :, c], sigma=5.5) for c in range(3)], axis=2)
    bloom_wide = np.stack([gaussian_filter(glow_src[:, :, c], sigma=20.0) for c in range(3)], axis=2)
    bloom = np.clip(bloom_tight * 0.30 + bloom_wide * 0.16, 0.0, 1.0)
    # Screen blend so bright highlights stay luminous without harsh clipping
    arr = 1.0 - (1.0 - arr) * (1.0 - bloom)

    # 7. Soft edge falloff into CarbonOLED black (#050608) around perimeter
    border_px = 22.0
    fx = np.minimum(xx, (w - 1) - xx) / border_px
    fy = np.minimum(yy, (h - 1) - yy) / border_px
    edge_fade = np.clip(np.minimum(fx, fy), 0.0, 1.0) ** 0.75
    # Blend very dark outer stone/black pixels cleanly to CarbonOLED #050608
    carbon = np.array([5.0 / 255.0, 6.0 / 255.0, 8.0 / 255.0], dtype=np.float32)
    # Keep inner artwork untouched; gently darken outermost 16px rim into CarbonOLED
    arr = arr * edge_fade[:, :, None] + carbon[None, None, :] * (1.0 - edge_fade[:, :, None])
    # Also ensure outer pure-black corner void matches CarbonOLED #050608 cleanly
    void_blend = np.clip((0.024 - lum_broad) / 0.024, 0.0, 1.0)
    arr = arr * (1.0 - void_blend[:, :, None]) + carbon[None, None, :] * void_blend[:, :, None]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_u8 = np.clip(np.round(arr * 255.0), 0, 255).astype(np.uint8)
    Image.fromarray(out_u8, mode="RGB").save(out_path, format="PNG", compress_level=4)


def main() -> int:
    parser = argparse.ArgumentParser(description="Refine 21 non-itsdone2000 stained-glass images")
    parser.add_argument("--source-dir", type=Path, default=Path("/home/techaeris/Pictures/LOTR Stain"))
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent.parent / "work" / "refined")
    parser.add_argument("--only", nargs="*", default=None, help="Optional filename substrings to process")
    args = parser.parse_args()

    sources = sorted(
        p for p in args.source_dir.iterdir()
        if p.is_file() and not p.name.startswith("itsdone2000_")
    )
    if args.only:
        sources = [p for p in sources if any(sub in p.name for sub in args.only)]

    print(f"Refining {len(sources)} non-itsdone2000 stained-glass images -> {args.output_dir}")
    for idx, src in enumerate(sources, 1):
        out = args.output_dir / f"{src.stem}.png"
        refine_stained_glass(src, out)
        print(f"  [{idx:02d}/{len(sources):02d}] {src.name} -> {out.name} ({out.stat().st_size // 1024} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
