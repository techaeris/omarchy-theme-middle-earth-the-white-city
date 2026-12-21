#!/usr/bin/env python3
"""Generate 3 centered widescreen 2880x1800 (16:10) Moonlit Marble on CarbonOLED
WebP wallpapers (Plates 34–36) from `/home/techaeris/Pictures/LOTR Stain/Full Walls/`
for "Middle Earth - The White City" (`middle-earth-the-white-city`).

- Preserves each source image's exact 16:9 widescreen aspect ratio (2368x1332)
  with ZERO cropping or stretching.
- Framed inside a carved white-marble & sterling-silver Gondor frame
  (#CBD5E1 / #94A3B8) set against pure CarbonOLED black (#050608) with a soft,
  cool moonlight-silver rim glow and >=64px top Waybar clearance.
- Clean bottom-center engraved plaque with eyebrow (`MIDDLE EARTH — THE WHITE CITY`),
  sterling-silver divider + star flourish, crisp wide-tracked title (#F8FAFC),
  and concise scene subtitle (#CBD5E1), plus discreet bottom-corner footer credit.
- Originals in `/home/techaeris/Pictures/LOTR Stain/Full Walls/` are NEVER modified.
"""

from __future__ import annotations

import argparse
import math
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2880, 1800
CARBON_OLED = (5, 6, 8)        # #050608
SILVER_WHITE = (248, 250, 252) # #F8FAFC
STERLING = (226, 232, 240)     # #E2E8F0
MARBLE_LIGHT = (203, 213, 225) # #CBD5E1
STEEL_SILVER = (148, 163, 184) # #94A3B8
MOONLIGHT = (125, 211, 252)    # #7DD3FC
MUTED_STONE = (100, 116, 139)  # #64748B


@dataclass(frozen=True)
class FullWallSpec:
    plate_num: int
    roman: str
    filename: str
    slug: str
    title: str
    subtitle: str
    artist: str = "techaeris"


FULL_WALLS: list[FullWallSpec] = [
    FullWallSpec(
        plate_num=34,
        roman="XXXIV",
        filename="wallpaperflare.com_wallpaper.jpg",
        slug="34-minas-tirith-the-white-city",
        title="MINAS TIRITH",
        subtitle="THE WHITE CITY  •  CITADEL OF THE SEVEN TIERS",
    ),
    FullWallSpec(
        plate_num=35,
        roman="XXXV",
        filename="1227852-1920x1080-desktop-full-hd-gondor-background-image.jpg",
        slug="35-battle-of-the-pelennor-fields",
        title="THE PELENNOR FIELDS",
        subtitle="RIDE OF THE ROHIRRIM  •  THE SIEGE OF GONDOR",
    ),
    FullWallSpec(
        plate_num=36,
        roman="XXXVI",
        filename="1228007-1920x1080-desktop-full-hd-gondor-background-photo.jpg",
        slug="36-citadel-of-mount-mindolluin",
        title="TOWER OF ECTHELION",
        subtitle="MOUNT MINDOLLUIN  •  FORTRESS OF THE STEWARDS",
    ),
]


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def tracked_text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, tracking: float) -> float:
    return sum(draw.textlength(ch, font=font) for ch in text) + tracking * max(0, len(text) - 1)


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    center_x: float,
    y: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: float = 3.0,
) -> float:
    widths = [draw.textlength(ch, font=font) for ch in text]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x = center_x - total_w / 2.0
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + tracking
    return total_w


def draw_star_flourish(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float) -> None:
    pts = [
        (cx, cy - r),
        (cx + r * 0.34, cy - r * 0.34),
        (cx + r, cy),
        (cx + r * 0.34, cy + r * 0.34),
        (cx, cy + r),
        (cx - r * 0.34, cy + r * 0.34),
        (cx - r, cy),
        (cx - r * 0.34, cy - r * 0.34),
    ]
    draw.polygon(pts, fill=(*SILVER_WHITE, 245), outline=(*MOONLIGHT, 210))


def build_widescreen_moonlit_canvas(x0: float, y0: float, fw: float, fh: float) -> Image.Image:
    """Pure CarbonOLED black (#050608) canvas with a soft, cool moonlight-silver
    rim glow radiating smoothly around the centered widescreen Gondor frame."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    canvas = np.zeros((H, W, 3), dtype=np.float32)
    canvas[:, :, 0] = CARBON_OLED[0]
    canvas[:, :, 1] = CARBON_OLED[1]
    canvas[:, :, 2] = CARBON_OLED[2]

    # Signed distance outside the widescreen rectangle
    x1 = x0 + fw
    y1 = y0 + fh
    dx = np.maximum(np.maximum(x0 - xx, 0.0), xx - x1)
    dy = np.maximum(np.maximum(y0 - yy, 0.0), yy - y1)
    dist = np.sqrt(dx * dx + dy * dy)

    # Tight moonlight rim glow hugging the carved marble molding + soft cool halo
    tight = np.exp(-(dist / 58.0) ** 1.65)
    broad = np.exp(-(dist / 175.0) ** 1.55)

    # Smooth fade to pure #050608 at screen perimeter
    edge_x = np.clip(np.minimum(xx, (W - 1) - xx) / 110.0, 0.0, 1.0)
    edge_y = np.clip(np.minimum(yy, (H - 1) - yy) / 48.0, 0.0, 1.0)
    falloff = (edge_x * edge_y) ** 0.85

    glow = (tight * 0.22 + broad * 0.085) * falloff
    silver = np.array(MARBLE_LIGHT, dtype=np.float32)
    moon = np.array(MOONLIGHT, dtype=np.float32)
    v_blend = np.clip((yy - y0) / max(1.0, fh), 0.0, 1.0)

    for ch in range(3):
        col_ch = silver[ch] * (0.64 - 0.14 * v_blend) + moon[ch] * (0.36 + 0.14 * v_blend)
        canvas[:, :, ch] += glow * col_ch

    arr = np.clip(canvas, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


def widescreen_gondor_frame_svg(x0: float, y0: float, fw: float, fh: float) -> str:
    """Carved white-marble & sterling-silver Gondor rectangular gallery frame
    with corner filigree stars, top White Tree/Star crest medallion (respecting
    >=62px Waybar clearance), and sculpted marble sill."""
    x1 = x0 + fw
    y1 = y0 + fh
    cx = x0 + fw / 2.0

    def rect_m(m: float, rx: float = 3.0) -> str:
        return f'x="{x0 - m:.1f}" y="{y0 - m:.1f}" width="{fw + 2 * m:.1f}" height="{fh + 2 * m:.1f}" rx="{rx:.1f}"'

    def star4(sx: float, sy: float, sz: float, fill: str = "#f8fafc", stroke: str = "#0e1117") -> str:
        return (
            f'<polygon points="{sx:.1f},{sy - sz:.1f} {sx + sz * 0.34:.1f},{sy - sz * 0.34:.1f} '
            f'{sx + sz:.1f},{sy:.1f} {sx + sz * 0.34:.1f},{sy + sz * 0.34:.1f} '
            f'{sx:.1f},{sy + sz:.1f} {sx - sz * 0.34:.1f},{sy + sz * 0.34:.1f} '
            f'{sx - sz:.1f},{sy:.1f} {sx - sz * 0.34:.1f},{sy - sz * 0.34:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="0.8"/>'
        )

    # Corner square marble medallions with 4-point sterling stars
    corner_coords = [
        (x0 - 20.0, y0 - 20.0),
        (x1 + 20.0, y0 - 20.0),
        (x0 - 20.0, y1 + 20.0),
        (x1 + 20.0, y1 + 20.0),
    ]
    corners_svg = []
    for ccx, ccy in corner_coords:
        corners_svg.append(
            f'    <rect x="{ccx - 12:.1f}" y="{ccy - 12:.1f}" width="24" height="24" rx="2.5" fill="#0d121c" stroke="url(#marbleOuter)" stroke-width="2.0"/>\n'
            f'    {star4(ccx, ccy, 7.5, "#e2e8f0", "#050608")}\n'
            f'    <circle cx="{ccx:.1f}" cy="{ccy:.1f}" r="1.8" fill="#7dd3fc"/>'
        )

    # Compact top-center Gondor star crest seated cleanly on the top marble cornice (top at y=60px)
    crest_cy = y0 - 20.0
    sill_x0 = x0 - 42.0
    sill_w = fw + 84.0
    sill_y0 = y1 + 20.0

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="marbleOuter" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e2e8f0" stop-opacity="0.94"/>
      <stop offset="34%" stop-color="#cbd5e1" stop-opacity="0.88"/>
      <stop offset="68%" stop-color="#94a3b8" stop-opacity="0.80"/>
      <stop offset="100%" stop-color="#475569" stop-opacity="0.86"/>
    </linearGradient>
    <linearGradient id="marbleInner" x1="100%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#94a3b8" stop-opacity="0.84"/>
      <stop offset="50%" stop-color="#cbd5e1" stop-opacity="0.90"/>
      <stop offset="100%" stop-color="#64748b" stop-opacity="0.78"/>
    </linearGradient>
    <linearGradient id="silverFiligree" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#94a3b8" stop-opacity="0.80"/>
      <stop offset="25%" stop-color="#f8fafc" stop-opacity="0.96"/>
      <stop offset="50%" stop-color="#7dd3fc" stop-opacity="0.84"/>
      <stop offset="75%" stop-color="#f8fafc" stop-opacity="0.96"/>
      <stop offset="100%" stop-color="#94a3b8" stop-opacity="0.80"/>
    </linearGradient>
    <linearGradient id="sillMarble" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="35%" stop-color="#64748b"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
  </defs>
  <g id="widescreen_gondor_frame">
    <!-- Outer carved white-marble molding -->
    <rect {rect_m(26.0, 4.0)} fill="none" stroke="#030406" stroke-width="14"/>
    <rect {rect_m(24.0, 3.5)} fill="none" stroke="url(#marbleOuter)" stroke-width="6.5"/>
    <rect {rect_m(24.0, 3.5)} fill="none" stroke="#f8fafc" stroke-opacity="0.48" stroke-width="1.2"/>
    <!-- Mid carved stone channel -->
    <rect {rect_m(15.5, 2.5)} fill="none" stroke="#0a0e16" stroke-width="10"/>
    <rect {rect_m(15.5, 2.5)} fill="none" stroke="url(#marbleInner)" stroke-width="3.6"/>
    <!-- Inner sterling-silver filigree bead -->
    <rect {rect_m(8.5, 1.5)} fill="none" stroke="#06080d" stroke-width="6.5"/>
    <rect {rect_m(8.5, 1.5)} fill="none" stroke="url(#silverFiligree)" stroke-width="1.6"/>
    <!-- Direct matte bezel hugging the widescreen artwork -->
    <rect x="{x0:.1f}" y="{y0:.1f}" width="{fw:.1f}" height="{fh:.1f}" fill="none" stroke="#050608" stroke-width="4.5"/>
    <rect x="{x0:.1f}" y="{y0:.1f}" width="{fw:.1f}" height="{fh:.1f}" fill="none" stroke="#cbd5e1" stroke-opacity="0.42" stroke-width="1.0"/>
    <!-- Corner carved Gondor star blocks -->
{chr(10).join(corners_svg)}
    <!-- Top-center Gondor cornice ornament (respects >=60px Waybar clearance) -->
    <polygon points="{cx - 72:.1f},{crest_cy:.1f} {cx - 22:.1f},{crest_cy - 8:.1f} {cx:.1f},{crest_cy - 15:.1f} {cx + 22:.1f},{crest_cy - 8:.1f} {cx + 72:.1f},{crest_cy:.1f} {cx + 22:.1f},{crest_cy + 8:.1f} {cx:.1f},{crest_cy + 12:.1f} {cx - 22:.1f},{crest_cy + 8:.1f}" fill="#0c111b" stroke="url(#marbleOuter)" stroke-width="1.8"/>
    {star4(cx, crest_cy - 1.0, 9.5, "#f8fafc", "#050608")}
    <circle cx="{cx:.1f}" cy="{crest_cy - 1.0:.1f}" r="2.2" fill="#7dd3fc"/>
    <circle cx="{cx - 32:.1f}" cy="{crest_cy:.1f}" r="2.0" fill="#cbd5e1"/>
    <circle cx="{cx + 32:.1f}" cy="{crest_cy:.1f}" r="2.0" fill="#cbd5e1"/>
    <!-- Carved white-marble gallery sill along bottom -->
    <rect x="{sill_x0 + 10:.1f}" y="{sill_y0:.1f}" width="{sill_w - 20:.1f}" height="8" rx="1.5" fill="url(#sillMarble)" stroke="#cbd5e1" stroke-opacity="0.58" stroke-width="1.0"/>
    <rect x="{sill_x0:.1f}" y="{sill_y0 + 8:.1f}" width="{sill_w:.1f}" height="10" rx="2" fill="#0e1117" stroke="#64748b" stroke-opacity="0.72" stroke-width="1.1"/>
    <line x1="{sill_x0 + 16:.1f}" y1="{sill_y0 + 1:.1f}" x2="{sill_x0 + sill_w - 16:.1f}" y2="{sill_y0 + 1:.1f}" stroke="#f8fafc" stroke-opacity="0.65" stroke-width="1.3"/>
  </g>
</svg>
'''


def render_svg_layer(svg_text: str, tmp_dir: Path) -> Image.Image:
    svg_path = tmp_dir / "widescreen_frame.svg"
    png_path = tmp_dir / "widescreen_frame.png"
    svg_path.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(W), "-h", str(H), str(svg_path), "-o", str(png_path)],
        check=True,
    )
    with Image.open(png_path) as im:
        return im.convert("RGBA")


def draw_bottom_center_plaque(
    img: Image.Image,
    cx: float,
    top_y: float,
    spec: FullWallSpec,
    font_paths: dict[str, str],
) -> None:
    """Clean bottom-center engraved Minas Tirith plaque beneath the framed image:
      - Eyebrow: MIDDLE EARTH — THE WHITE CITY (#CBD5E1 / #94A3B8)
      - Thin sterling-silver divider rule with small star/diamond flourish
      - Character / Scene Title (#F8FAFC)
      - Concise scene subtitle below (#CBD5E1)
    """
    draw = ImageDraw.Draw(img)
    f_eyebrow = ImageFont.truetype(font_paths["gondor"], 18)
    f_title = ImageFont.truetype(font_paths["gondor"], 46)
    f_sub = ImageFont.truetype(font_paths["serif"], 22)

    title_w = tracked_text_width(draw, spec.title, f_title, 6.2)
    sub_w = tracked_text_width(draw, spec.subtitle, f_sub, 3.8)
    plaque_w = max(840.0, min(1320.0, max(title_w, sub_w) + 210.0))
    plaque_h = 204.0

    x0 = cx - plaque_w / 2.0
    x1 = cx + plaque_w / 2.0
    y0 = top_y
    y1 = top_y + plaque_h

    # Engraved CarbonOLED / Minas Tirith Shadow plaque body
    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=5,
        fill=(9, 12, 18, 232),
        outline=(100, 116, 139, 155),
        width=1,
    )
    # Inner subtle silver hairline inset
    draw.rounded_rectangle(
        [x0 + 5, y0 + 5, x1 - 5, y1 - 5],
        radius=3,
        fill=None,
        outline=(203, 213, 225, 48),
        width=1,
    )
    # Top sterling-silver bevel highlight
    draw.line([(x0 + 34, y0 + 1), (x1 - 34, y0 + 1)], fill=(*MARBLE_LIGHT, 180), width=1)
    # Left & right moonlight diamond rivets
    mid_y = (y0 + y1) / 2.0
    for rx in (x0 + 18, x1 - 18):
        draw.polygon(
            [(rx, mid_y - 5), (rx + 5, mid_y), (rx, mid_y + 5), (rx - 5, mid_y)],
            fill=(*MOONLIGHT, 195),
        )

    # 1. Eyebrow
    draw_tracked_text(
        draw,
        cx,
        y0 + 22,
        "MIDDLE EARTH  —  THE WHITE CITY",
        f_eyebrow,
        (*MARBLE_LIGHT, 230),
        tracking=5.6,
    )

    # 2. Thin sterling-silver divider rule with small star/diamond flourish
    rule_y = y0 + 58
    rule_half = min(plaque_w * 0.30, 290.0)
    draw.line([(cx - rule_half, rule_y), (cx - 18, rule_y)], fill=(*MARBLE_LIGHT, 195), width=2)
    draw.line([(cx + 18, rule_y), (cx + rule_half, rule_y)], fill=(*MARBLE_LIGHT, 195), width=2)
    draw.line([(cx - rule_half - 48, rule_y), (cx - rule_half, rule_y)], fill=(*STEEL_SILVER, 80), width=1)
    draw.line([(cx + rule_half, rule_y), (cx + rule_half + 48, rule_y)], fill=(*STEEL_SILVER, 80), width=1)
    draw.ellipse([cx - 29, rule_y - 2, cx - 25, rule_y + 2], fill=(*MOONLIGHT, 205))
    draw.ellipse([cx + 25, rule_y - 2, cx + 29, rule_y + 2], fill=(*MOONLIGHT, 205))
    draw_star_flourish(draw, cx, rule_y, 8.0)

    # 3. Scene Title in crisp wide-tracked serif white #F8FAFC
    title_y = y0 + 82
    draw_tracked_text(draw, cx, title_y + 2, spec.title, f_title, (*MOONLIGHT, 42), tracking=6.2)
    draw_tracked_text(draw, cx, title_y, spec.title, f_title, (*SILVER_WHITE, 250), tracking=6.2)

    # 4. Concise Scene Subtitle below (#CBD5E1)
    sub_y = y0 + 148
    draw_tracked_text(draw, cx, sub_y, spec.subtitle, f_sub, (*MARBLE_LIGHT, 224), tracking=3.8)


def compose_full_wall(
    source_dir: Path,
    spec: FullWallSpec,
    out_path: Path,
    preview_path: Path | None,
    tmp_dir: Path,
    font_paths: dict[str, str],
) -> None:
    src_path = source_dir / spec.filename
    with Image.open(src_path) as raw:
        art = raw.convert("RGB")
        src_w, src_h = art.size

    # Preserve exact natural aspect ratio inside centered widescreen frame
    # Max bounds: 2368x1332 (exact 16:9), top image y0=102 -> outer frame top ~76px, crest top ~62px (>=60px Waybar clearance)
    max_w, max_h = 2368, 1332
    scale = min(max_w / src_w, max_h / src_h)
    fw = int(round(src_w * scale))
    fh = int(round(src_h * scale))
    x0 = (W - fw) / 2.0
    y0 = 104.0

    # 1. Pure CarbonOLED canvas with soft moonlight-silver rim glow around border
    canvas = build_widescreen_moonlit_canvas(x0, y0, fw, fh)

    # 2. Soft silver glow hugging the framed image + composite intact widescreen artwork
    art_resized = art.resize((fw, fh), Image.Resampling.LANCZOS)
    if fw > src_w:
        art_resized = art_resized.filter(ImageFilter.UnsharpMask(radius=1.0, percent=38, threshold=2))

    glow_pad = 28
    glow_box = Image.new("RGBA", (fw + glow_pad * 2, fh + glow_pad * 2), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_box)
    gdraw.rectangle(
        [glow_pad - 6, glow_pad - 6, glow_pad + fw + 6, glow_pad + fh + 6],
        fill=(*MARBLE_LIGHT, 48),
    )
    glow_box = glow_box.filter(ImageFilter.GaussianBlur(16))
    canvas.alpha_composite(glow_box, (int(round(x0)) - glow_pad, int(round(y0)) - glow_pad))
    canvas.paste(art_resized, (int(round(x0)), int(round(y0))))

    # 3. Composite crisp SVG carved white-marble & sterling-silver Gondor frame
    svg_text = widescreen_gondor_frame_svg(x0, y0, fw, fh)
    frame_layer = render_svg_layer(svg_text, tmp_dir)
    canvas.alpha_composite(frame_layer)

    # 4. Bottom-center engraved nameplate plaque
    sill_bot = y0 + fh + 38.0
    draw_bottom_center_plaque(canvas, W / 2.0, sill_bot + 32.0, spec, font_paths)

    # 5. Discreet bottom-corner attribution footer
    draw = ImageDraw.Draw(canvas)
    f_credit = ImageFont.truetype(font_paths["mono"], 13)
    if spec.filename.startswith("itsdone2000_") or spec.artist == "itsdone2000":
        credit_text = "ART BY @ITSDONE2000  •  BUILT BY TECHAERIS"
    else:
        credit_text = "BUILT BY TECHAERIS"
    cw = draw.textlength(credit_text, font=f_credit)
    draw.text((W - 48 - cw, H - 34), credit_text, font=f_credit, fill=(*MUTED_STONE, 175))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_rgb = canvas.convert("RGB")
    final_rgb.save(out_path, format="WEBP", quality=90, method=6)

    if preview_path is not None:
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        thumb = final_rgb.resize((960, 600), Image.Resampling.LANCZOS)
        thumb.save(preview_path, format="WEBP", quality=86, method=6)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Plates 34–36 widescreen Gondor wallpapers")
    parser.add_argument("--source-dir", type=Path, default=Path("/home/techaeris/Pictures/LOTR Stain/Full Walls"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--preview-dir", type=Path, default=None)
    args = parser.parse_args()

    font_paths = {
        "gondor": resolve_font("Copperplate Gothic Bold"),
        "serif": resolve_font("Garamond:style=Bold"),
        "mono": resolve_font("JetBrainsMono Nerd Font:style=Regular"),
    }

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for sp in FULL_WALLS:
            out_file = args.output_dir / f"{sp.slug}.webp"
            prev_file = (args.preview_dir / f"preview-{sp.slug}.webp") if args.preview_dir else None
            compose_full_wall(args.source_dir, sp, out_file, prev_file, tmp_dir, font_paths)
            print(f"  [OK] {out_file.name} ({out_file.stat().st_size // 1024} KiB) <- {sp.filename}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
