#!/usr/bin/env python3
"""Render all PII-free showcase artwork & previews for "Middle Earth - The White City":
  - assets/hero.png (1920x1080 hero banner matching recent Omarchy theme format)
  - preview.png (1920x1200 PII-free Omarchy desktop + Ghostty Fastfetch + Palette Matrix)
  - assets/launcher-menu-preview.webp (Walker Launcher, Omarchy Menu & Mako Toast)
  - assets/lockscreen-white-city-moonlight.webp (WhiteCityMoonlight.qml — PII-free)
  - assets/lockscreen-minas-tirith-gold.webp (MinasTirithGold.qml — PII-free)
  - assets/fastfetch-preview.webp (Ghostty Fastfetch terminal preview — user@omarchy)
  - assets/screensaver-preview.webp (White Tree of Gondor ASCII Screensaver preview)

Run with:
  uv run --with pillow python3 scripts/render-previews.py
"""

from __future__ import annotations

import io
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parent.parent
ASSETS = REPO / "assets"
BGS = REPO / "backgrounds"

# Exact Middle Earth - The White City Palette
OLED_BLACK = (0, 0, 0)
BG = (5, 6, 8)                  # #050608 CarbonOLED Black
PANEL = (14, 17, 23)            # #0E1117 Minas Tirith Shadow
RAISED = (26, 33, 48)           # #1A2130 Carved Stone
SEL_STEEL = (22, 36, 54)        # #162436 Selection Steel
SILVER_WHITE = (248, 250, 252)  # #F8FAFC Sterling Silver / White Tree
STERLING = (226, 232, 240)      # #E2E8F0 Silver Marble
MARBLE = (203, 213, 225)        # #CBD5E1 Carved White Marble
MOONLIGHT = (125, 211, 252)     # #7DD3FC Moonlight / Andúril Steel Blue
STEEL = (148, 163, 184)         # #94A3B8 Steel Silver
GOLD = (212, 175, 55)           # #D4AF37 Gondor Gold
TORCH = (251, 191, 36)          # #FBBF24 Torchlight Amber
EMERALD = (16, 185, 129)        # #10B981 Ithilien Emerald
BRIGHT_EMERALD = (52, 211, 153) # #34D399 Bright Emerald
CRIMSON = (220, 38, 38)         # #DC2626 Mordor Crimson
BRIGHT_CRIMSON = (239, 68, 68)  # #EF4444 Bright Crimson
MUTED = (100, 116, 139)         # #64748B Muted Stone
AMETHYST = (167, 139, 250)      # #A78BFA Moonlight Amethyst


def font_path(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def render_svg(svg_text: str, w: int, h: int) -> Image.Image:
    proc = subprocess.run(
        ["rsvg-convert", "-w", str(w), "-h", str(h), "--format=png"],
        input=svg_text.encode("utf-8"),
        capture_output=True,
        check=True,
    )
    return Image.open(io.BytesIO(proc.stdout)).convert("RGBA")


def load_fonts() -> tuple[str, str, str, str]:
    gondor = font_path("Copperplate Gothic Bold")
    serif = font_path("Garamond:style=Bold")
    mono_b = font_path("JetBrainsMono Nerd Font:style=Bold")
    mono_r = font_path("JetBrainsMono Nerd Font:style=Regular")
    return gondor, serif, mono_b, mono_r


def draw_gradient_bar(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    c_start: tuple[int, int, int],
    c_mid: tuple[int, int, int],
    c_end: tuple[int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    w = max(1, x1 - x0)
    for dx in range(w):
        t = dx / max(1, w - 1)
        if t < 0.55:
            u = t / 0.55
            col = tuple(int(c_start[k] * (1 - u) + c_mid[k] * u) for k in range(3))
        else:
            u = (t - 0.55) / 0.45
            col = tuple(int(c_mid[k] * (1 - u) + c_end[k] * u) for k in range(3))
        draw.line([(x0 + dx, y0), (x0 + dx, y1)], fill=(*col, 255))


def extract_lancet_crop(plate_name: str, align_left: bool, is_1_to_2: bool) -> Image.Image:
    """Extract the full stained-glass lancet art region cleanly from a solo 2880x1800 plate
    (without ever reading or committing raw originals from ~/Pictures/LOTR Stain/)."""
    with Image.open(BGS / plate_name) as im:
        rgb = im.convert("RGB")
        if is_1_to_2:
            art_h, art_w, margin = 1320, 660, 295
        else:
            art_h, art_w, margin = 1300, 711, 270
        x0 = margin if align_left else (2880 - margin - art_w)
        # Slight 6px inset inside bezel so zero dark border bleeds into hero crop
        return rgb.crop((x0 + 6, 336 + 6, x0 + art_w - 6, 336 + art_h - 6))


def pointed_arch_mask(w: int, h: int, arch_h: int) -> Image.Image:
    sw, sh, sah = w * 2, h * 2, arch_h * 2
    cx = sw / 2.0
    ctrl_y = sah * 0.34
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}">'
        f'<path d="M 2,{sh - 2} L 2,{sah} Q 2,{ctrl_y:.1f} {cx:.1f},2 Q {sw - 2},{ctrl_y:.1f} {sw - 2},{sah} L {sw - 2},{sh - 2} Z" fill="#ffffff"/>'
        f'</svg>'
    )
    rendered = render_svg(svg, sw, sh).split()[-1]
    return rendered.resize((w, h), Image.Resampling.LANCZOS)


def render_hero_png() -> None:
    """Render 1920x1080 assets/hero.png matching Cathedral of Magic & The Manhattan Project
    exact dimensions (1920x1080), aspect ratio (16:9), and 3-column + bottom-banner framing."""
    W, H = 1920, 1080
    base = Image.new("RGBA", (W, H), (*BG, 255))

    # Subtle CarbonOLED drafting grid in sterling silver & moonlight blue
    grid = []
    for x in range(80, W, 80):
        op = "0.052" if x % 320 == 0 else "0.020"
        col = "#7DD3FC" if x % 320 == 0 else "#64748B"
        grid.append(f'<line x1="{x}" y1="26" x2="{x}" y2="{H - 26}" stroke="{col}" stroke-width="1" stroke-opacity="{op}"/>')
    for y in range(80, H, 80):
        op = "0.052" if y % 320 == 0 else "0.020"
        col = "#CBD5E1" if y % 320 == 0 else "#64748B"
        grid.append(f'<line x1="26" y1="{y}" x2="{W - 26}" y2="{y}" stroke="{col}" stroke-width="1" stroke-opacity="{op}"/>')

    # Exact 10 Theme Palette Swatches requested
    swatch_hexes = [
        "#050608", "#0E1117", "#F8FAFC", "#E2E8F0", "#7DD3FC",
        "#94A3B8", "#D4AF37", "#FBBF24", "#10B981", "#DC2626",
    ]
    pill_w, pill_h, pill_gap = 46, 14, 14
    total_sw_w = len(swatch_hexes) * pill_w + (len(swatch_hexes) - 1) * pill_gap
    sx0 = (W - total_sw_w) / 2.0
    swatches_svg = []
    for idx, hx in enumerate(swatch_hexes):
        px = sx0 + idx * (pill_w + pill_gap)
        border = "#64748B" if hx in ("#050608", "#0E1117") else hx
        swatches_svg.append(
            f'<rect x="{px:.1f}" y="876" width="{pill_w}" height="{pill_h}" rx="7" fill="{hx}" stroke="{border}" stroke-width="1.2"/>'
        )

    cy = 358
    # Glowing Triptych Centerpiece: Legolas (left), Aragorn (tall center), Gandalf & The Balrog (right)
    triptych_windows = [
        # (cx, y_top, w, h, arch_h, rim_hex, plate, align_left, is_1_to_2)
        (730, 152, 186, 412, 62, "#CBD5E1", "06-legolas-greenleaf.webp", False, True),
        (960, 114, 216, 468, 72, "#F8FAFC", "01-aragorn-anduril-white-tree.webp", True, False),
        (1190, 152, 186, 412, 62, "#CBD5E1", "02-gandalf-and-the-balrog.webp", False, True),
    ]

    # Cool moonlight-silver rim halos behind the 3 centerpiece Gondor lancets
    halo_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(halo_layer)
    halo_rgbs = [MARBLE, MOONLIGHT, MARBLE]
    for (wcx, wy, ww, wh, _, _, _, _, _), hrgb in zip(triptych_windows, halo_rgbs):
        pad = 36
        hdraw.ellipse(
            [wcx - ww // 2 - pad, wy - pad, wcx + ww // 2 + pad, wy + wh + pad],
            fill=(*hrgb, 58),
        )
    halo_layer = halo_layer.filter(ImageFilter.GaussianBlur(44))
    base.alpha_composite(halo_layer)

    # Seven Stars arc for the left card White Tree emblem
    left_stars = []
    for s_i in range(7):
        ang = math.radians(-150 + s_i * 20)
        sx = 341 + math.cos(ang) * 32
        sy = 310 + math.sin(ang) * 26
        r_s = 3.2 if s_i == 3 else 2.0
        col = "#D4AF37" if s_i == 3 else "#F8FAFC"
        left_stars.append(
            f'<polygon points="{sx:.1f},{sy - r_s:.1f} {sx + r_s * 0.35:.1f},{sy - r_s * 0.35:.1f} '
            f'{sx + r_s:.1f},{sy:.1f} {sx + r_s * 0.35:.1f},{sy + r_s * 0.35:.1f} '
            f'{sx:.1f},{sy + r_s:.1f} {sx - r_s * 0.35:.1f},{sy + r_s * 0.35:.1f} '
            f'{sx - r_s:.1f},{sy:.1f} {sx - r_s * 0.35:.1f},{sy - r_s * 0.35:.1f}" fill="{col}"/>'
        )

    svg_backdrop = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="gondorGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#94A3B8"/>
      <stop offset="30%" stop-color="#F8FAFC"/>
      <stop offset="62%" stop-color="#7DD3FC"/>
      <stop offset="86%" stop-color="#D4AF37"/>
      <stop offset="100%" stop-color="#94A3B8"/>
    </linearGradient>
    <linearGradient id="leftBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F8FAFC"/>
      <stop offset="65%" stop-color="#7DD3FC"/>
      <stop offset="100%" stop-color="#D4AF37"/>
    </linearGradient>
    <linearGradient id="rightBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#D4AF37"/>
      <stop offset="45%" stop-color="#7DD3FC"/>
      <stop offset="100%" stop-color="#F8FAFC"/>
    </linearGradient>
  </defs>

  <!-- CarbonOLED Drafting Grid -->
  <g>{"".join(grid)}</g>

  <!-- Carved White-Marble & Sterling-Silver Gondor Archway Framing behind Centerpiece -->
  <path d="M 596,602 L 596,294 Q 596,118 960,62 Q 1324,118 1324,294 L 1324,602 Z"
        fill="#080b12" fill-opacity="0.70" stroke="#94A3B8" stroke-opacity="0.45" stroke-width="2.4"/>
  <path d="M 610,592 L 610,298 Q 610,134 960,80 Q 1310,134 1310,298 L 1310,592 Z"
        fill="none" stroke="#CBD5E1" stroke-opacity="0.28" stroke-width="1.3" stroke-dasharray="8 8"/>

  <!-- Outer Frame & Corner Accents (exact format match to recent themes) -->
  <rect x="24" y="24" width="{W - 48}" height="{H - 48}" fill="none" stroke="#1e2636" stroke-width="1.5"/>
  <!-- Top-left diagonal Gondor stripes -->
  <g stroke-width="6" stroke-linecap="butt">
    <line x1="24" y1="88" x2="88" y2="24" stroke="#F8FAFC"/>
    <line x1="24" y1="112" x2="112" y2="24" stroke="#7DD3FC"/>
    <line x1="24" y1="136" x2="136" y2="24" stroke="#D4AF37"/>
    <line x1="24" y1="160" x2="160" y2="24" stroke="#10B981"/>
  </g>
  <!-- Bottom-right diagonal Gondor stripes -->
  <g stroke-width="7" stroke-linecap="butt">
    <line x1="{W - 190}" y1="{H - 24}" x2="{W - 24}" y2="{H - 190}" stroke="#F8FAFC"/>
    <line x1="{W - 160}" y1="{H - 24}" x2="{W - 24}" y2="{H - 160}" stroke="#7DD3FC"/>
    <line x1="{W - 130}" y1="{H - 24}" x2="{W - 24}" y2="{H - 130}" stroke="#D4AF37"/>
    <line x1="{W - 100}" y1="{H - 24}" x2="{W - 24}" y2="{H - 100}" stroke="#10B981"/>
  </g>
  <!-- Top-right & Bottom-left corner ticks -->
  <path d="M {W - 72},24 L {W - 24},24 L {W - 24},72 M 24,{H - 72} L 24,{H - 24} L 72,{H - 24}" fill="none" stroke="#CBD5E1" stroke-width="3"/>

  <!-- Top Center Accent Rule -->
  <rect x="780" y="46" width="360" height="3" rx="1.5" fill="url(#gondorGrad)"/>

  <!-- Horizontal Dashed Connectors + Sterling Star Nodes -->
  <line x1="506" y1="{cy}" x2="596" y2="{cy}" stroke="#94A3B8" stroke-width="1.2" stroke-dasharray="4 6" stroke-opacity="0.60"/>
  <polygon points="551,{cy - 8} 559,{cy} 551,{cy + 8} 543,{cy}" fill="#7DD3FC"/>
  <line x1="1324" y1="{cy}" x2="1414" y2="{cy}" stroke="#94A3B8" stroke-width="1.2" stroke-dasharray="4 6" stroke-opacity="0.60"/>
  <polygon points="1369,{cy - 8} 1377,{cy} 1369,{cy + 8} 1361,{cy}" fill="#D4AF37"/>

  <!-- LEFT SIDE CARD: THE WHITE CITY -->
  <g>
    <rect x="176" y="138" width="330" height="444" rx="8" fill="#0E1117" stroke="#232c3d" stroke-width="1.5"/>
    <rect x="206" y="138" width="270" height="3.5" rx="1.5" fill="url(#leftBar)"/>
    <text x="341" y="182" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13.2" font-weight="700" letter-spacing="2.6" fill="#E2E8F0">CARBON OLED // GONDOR</text>
    <line x1="230" y1="202" x2="452" y2="202" stroke="#7DD3FC" stroke-width="1" stroke-opacity="0.35"/>

    <!-- Minimal White Tree of Gondor & Lancet Icon -->
    <circle cx="341" cy="316" r="82" fill="#050608" stroke="#232c3d" stroke-width="1.5"/>
    <path d="M 301,368 L 301,310 Q 301,270 341,250 Q 381,270 381,310 L 381,368 Z" fill="none" stroke="#CBD5E1" stroke-width="2.4"/>
    <!-- White Tree Silhouette -->
    <line x1="341" y1="360" x2="341" y2="306" stroke="#F8FAFC" stroke-width="3.0" stroke-linecap="round"/>
    <path d="M 341,340 Q 322,332 314,316 M 341,340 Q 360,332 368,316" fill="none" stroke="#E2E8F0" stroke-width="2.0" stroke-linecap="round"/>
    <path d="M 341,326 Q 327,316 322,302 M 341,326 Q 355,316 360,302" fill="none" stroke="#F8FAFC" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 326,362 Q 341,356 356,362" fill="none" stroke="#7DD3FC" stroke-width="1.6" stroke-linecap="round"/>
    {"".join(left_stars)}

    <text x="341" y="458" text-anchor="middle" font-family="Copperplate Gothic Bold, Garamond, serif" font-size="22" font-weight="800" letter-spacing="2.2" fill="#F8FAFC">THE WHITE CITY</text>
    <text x="341" y="496" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13.2" font-weight="700" letter-spacing="1.8" fill="#7DD3FC">36 PLATES • 2880 × 1800 WEBP</text>
    <text x="341" y="524" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="11.6" letter-spacing="1.4" fill="#94A3B8">27 LANCETS • 6 COLLAGES</text>
    <text x="341" y="546" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="11.6" letter-spacing="1.5" fill="#D4AF37">+ 3 FULL-SIZE FRAMED WALLS</text>
  </g>

  <!-- RIGHT SIDE CARD: GONDOR SUITE -->
  <g>
    <rect x="1414" y="138" width="330" height="444" rx="8" fill="#0E1117" stroke="#232c3d" stroke-width="1.5"/>
    <rect x="1444" y="138" width="270" height="3.5" rx="1.5" fill="url(#rightBar)"/>
    <text x="1579" y="182" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13.2" font-weight="700" letter-spacing="2.4" fill="#E2E8F0">ANDÚRIL // MINAS TIRITH</text>
    <line x1="1468" y1="202" x2="1690" y2="202" stroke="#D4AF37" stroke-width="1" stroke-opacity="0.40"/>

    <!-- Minimal Andúril Blade & Gondor Star Seal Icon -->
    <circle cx="1579" cy="316" r="82" fill="#050608" stroke="#232c3d" stroke-width="1.5"/>
    <circle cx="1579" cy="316" r="60" fill="none" stroke="#94A3B8" stroke-width="1.4" stroke-opacity="0.50" stroke-dasharray="6 5"/>
    <!-- Vertical Forged Andúril Sword -->
    <polygon points="1579,256 1585,274 1584,344 1574,344 1573,274" fill="#E2E8F0" stroke="#050608" stroke-width="1.2"/>
    <line x1="1579" y1="264" x2="1579" y2="338" stroke="#7DD3FC" stroke-width="1.8"/>
    <!-- Crossguard & Pommel -->
    <path d="M 1554,344 Q 1579,352 1604,344" fill="none" stroke="#D4AF37" stroke-width="3.2" stroke-linecap="round"/>
    <line x1="1579" y1="346" x2="1579" y2="368" stroke="#CBD5E1" stroke-width="3.2"/>
    <circle cx="1579" cy="371" r="4.5" fill="#D4AF37"/>
    <!-- Radiant Star behind blade tip -->
    <polygon points="1579,244 1582,252 1590,255 1582,258 1579,266 1576,258 1568,255 1576,252" fill="#7DD3FC" fill-opacity="0.92"/>

    <text x="1579" y="458" text-anchor="middle" font-family="Copperplate Gothic Bold, Garamond, serif" font-size="22" font-weight="800" letter-spacing="2.2" fill="#F8FAFC">GONDOR SUITE</text>
    <text x="1579" y="496" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13.2" font-weight="700" letter-spacing="1.8" fill="#7DD3FC">ANDÚRIL DUAL CURSORS</text>
    <text x="1579" y="524" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="12.5" letter-spacing="2.2" fill="#94A3B8">QML LOCK • FASTFETCH</text>
    <text x="1579" y="546" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="11.6" letter-spacing="1.8" fill="#D4AF37">SCREENSAVER • SHELL</text>
  </g>

  <!-- BOTTOM BANNER CARD -->
  <g>
    <rect x="276" y="676" width="1368" height="296" rx="10" fill="#0E1117" stroke="#232c3d" stroke-width="1.6"/>
    <rect x="336" y="676" width="1248" height="4" rx="2" fill="url(#gondorGrad)"/>

    <!-- Title with soft moonlight-blue glow shadow -->
    <text x="962" y="772" text-anchor="middle" font-family="Copperplate Gothic Bold, Garamond, serif" font-size="58" font-weight="800" letter-spacing="6.5" fill="#7DD3FC" fill-opacity="0.34">MIDDLE EARTH — THE WHITE CITY</text>
    <text x="960" y="769" text-anchor="middle" font-family="Copperplate Gothic Bold, Garamond, serif" font-size="58" font-weight="800" letter-spacing="6.5" fill="#F8FAFC">MIDDLE EARTH — THE WHITE CITY</text>

    <!-- Subtitle -->
    <text x="960" y="830" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="20.5" font-weight="500" letter-spacing="6.2" fill="#CBD5E1">A LORD OF THE RINGS THEME  •  OMARCHY 4.6+</text>

    <!-- Exact 10-Swatch Palette Row -->
    {"".join(swatches_svg)}

    <!-- Footer Attribution Line -->
    <text x="960" y="936" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="14.5" font-weight="500" letter-spacing="4.2" fill="#94A3B8">ARTWORK BY @ITSDONE2000 &amp; TECHAERIS  •  BUILT BY TECHAERIS</text>
  </g>

  <!-- Bottom-right Colophon -->
  <text x="1720" y="1032" text-anchor="end" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="16" letter-spacing="3.2" fill="#64748B">built by TECHAERIS</text>
</svg>"""

    base.alpha_composite(render_svg(svg_backdrop, W, H))

    # Composite the 3 stained-glass lancets into the centerpiece + sterling-silver marble frames
    frame_svg_parts = []
    for wcx, wy, ww, wh, arch_h, rim_hex, plate, align_left, is_1_to_2 in triptych_windows:
        wx0 = wcx - ww // 2
        art = extract_lancet_crop(plate, align_left, is_1_to_2)
        art_resized = art.resize((ww, wh), Image.Resampling.LANCZOS).convert("RGBA")
        mask = pointed_arch_mask(ww, wh, arch_h)
        clipped = Image.new("RGBA", (ww, wh), (0, 0, 0, 0))
        clipped.paste(art_resized, (0, 0), mask)
        base.alpha_composite(clipped, (wx0, wy))

        wx1 = wx0 + ww
        wy_bot = wy + wh
        spring = wy + arch_h
        ctrl_y = wy + arch_h * 0.34
        outer_d = (
            f"M {wx0 - 7},{wy_bot + 4} L {wx0 - 7},{spring} "
            f"Q {wx0 - 7},{ctrl_y - 4:.1f} {wcx},{wy - 9} "
            f"Q {wx1 + 7},{ctrl_y - 4:.1f} {wx1 + 7},{spring} "
            f"L {wx1 + 7},{wy_bot + 4} Z"
        )
        inner_d = (
            f"M {wx0},{wy_bot} L {wx0},{spring} "
            f"Q {wx0},{ctrl_y:.1f} {wcx},{wy} "
            f"Q {wx1},{ctrl_y:.1f} {wx1},{spring} "
            f"L {wx1},{wy_bot} Z"
        )
        frame_svg_parts.append(
            f'<path d="{outer_d}" fill="none" stroke="#475569" stroke-width="6.5"/>'
            f'<path d="{outer_d}" fill="none" stroke="{rim_hex}" stroke-opacity="0.86" stroke-width="1.9"/>'
            f'<path d="{inner_d}" fill="none" stroke="#050608" stroke-width="5.2"/>'
            f'<path d="{inner_d}" fill="none" stroke="#7DD3FC" stroke-opacity="0.52" stroke-width="1.2"/>'
            f'<rect x="{wx0 - 13}" y="{wy_bot + 2}" width="{ww + 26}" height="8" rx="1.5" fill="#161b26" stroke="#CBD5E1" stroke-opacity="0.70" stroke-width="1.1"/>'
            f'<polygon points="{wcx},{wy - 22} {wcx + 5},{wy - 14} {wcx},{wy - 6} {wcx - 5},{wy - 14}" fill="#F8FAFC" stroke="#050608" stroke-width="1"/>'
            f'<circle cx="{wcx}" cy="{wy - 14}" r="1.8" fill="#7DD3FC"/>'
        )

    triptych_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        + "".join(frame_svg_parts)
        + "</svg>"
    )
    base.alpha_composite(render_svg(triptych_svg, W, H))

    out_png = ASSETS / "hero.png"
    base.convert("RGB").save(out_png, format="PNG", optimize=True)
    print(f"Rendered {out_png} ({W}x{H}, {out_png.stat().st_size // 1024} KiB)")


def render_desktop_preview_png(mono_b: str, mono_r: str) -> None:
    """Render 1920x1200 100% PII-free Omarchy desktop showcase (`preview.png`):
    clean Waybar (no calendar/location/accounts), Ghostty Fastfetch (user@omarchy),
    and floating Moonlit Marble Palette Matrix beside Hero Plate 01 (Aragorn)."""
    W, H = 1920, 1200
    with Image.open(BGS / "01-aragorn-anduril-white-tree.webp") as bg:
        img = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)

    draw = ImageDraw.Draw(img)
    f_bar_b = ImageFont.truetype(mono_b, 15)
    f_bar_r = ImageFont.truetype(mono_r, 15)
    f_art = ImageFont.truetype(mono_r, 16)
    f_key = ImageFont.truetype(mono_b, 15)
    f_val = ImageFont.truetype(mono_r, 15)
    f_sm_b = ImageFont.truetype(mono_b, 14)
    f_sm_r = ImageFont.truetype(mono_r, 14)

    # 1. Clean PII-Free Omarchy Top Bar (zero calendar events, location, or personal indicators)
    draw.rectangle([0, 0, W, 38], fill=(*BG, 246))
    draw.line([(0, 38), (W, 38)], fill=(*RAISED, 255), width=1)
    wx = 18
    for ws in range(1, 6):
        active = (ws == 1)
        fill_c = STERLING if active else PANEL
        txt_c = OLED_BLACK if active else MUTED
        draw.rounded_rectangle([wx, 7, wx + 26, 31], radius=3, fill=(*fill_c, 255), outline=(*MOONLIGHT, 180) if active else (*RAISED, 255), width=1)
        draw.text((wx + 8, 10), str(ws), font=f_bar_b, fill=(*txt_c, 255))
        wx += 34
    draw.text((wx + 12, 10), "◆  MIDDLE EARTH — THE WHITE CITY", font=f_bar_b, fill=(*SILVER_WHITE, 255))
    mid_txt = "21:42  //  OMARCHY 4.6+"
    draw.text((W // 2 - draw.textlength(mid_txt, font=f_bar_b) / 2, 10), mid_txt, font=f_bar_b, fill=(*MOONLIGHT, 255))
    right_txt = "CPU 4%  •  MEM 22%  •  VOL 80%"
    draw.text((W - 22 - draw.textlength(right_txt, font=f_bar_r), 10), right_txt, font=f_bar_r, fill=(*STERLING, 235))

    # 2. Ghostty Terminal Window (PII-free user@omarchy Fastfetch) positioned in the open right half
    gx0, gy0, gx1, gy1 = 688, 86, 1856, 682
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([gx0 + 10, gy0 + 14, gx1 + 10, gy1 + 14], radius=6, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(sh)

    draw = ImageDraw.Draw(img)
    draw.rectangle([gx0, gy0, gx1, gy1], fill=(*BG, 246))
    draw.rectangle([gx0, gy0, gx1, gy0 + 38], fill=(*PANEL, 255))
    draw.line([(gx0, gy0 + 38), (gx1, gy0 + 38)], fill=(*RAISED, 255), width=1)
    draw.text((gx0 + 20, gy0 + 11), "◆  ghostty  //  user@omarchy:~  —  fastfetch", font=f_sm_r, fill=(*STEEL, 255))
    draw.ellipse([gx1 - 76, gy0 + 13, gx1 - 64, gy0 + 25], fill=(*EMERALD, 255))
    draw.ellipse([gx1 - 54, gy0 + 13, gx1 - 42, gy0 + 25], fill=(*GOLD, 255))
    draw.ellipse([gx1 - 32, gy0 + 13, gx1 - 20, gy0 + 25], fill=(*CRIMSON, 255))

    # 45deg Active Hyprland Border (#E2E8F0 -> #7DD3FC)
    bw = 3
    draw_gradient_bar(img, gx0, gy0, gx1, gy0 + bw, SILVER_WHITE, MARBLE, MOONLIGHT)
    draw_gradient_bar(img, gx0, gy1 - bw, gx1, gy1, STERLING, MOONLIGHT, STEEL)
    draw = ImageDraw.Draw(img)
    draw.rectangle([gx0, gy0, gx0 + bw, gy1], fill=(*STERLING, 255))
    draw.rectangle([gx1 - bw, gy0, gx1, gy1], fill=(*MOONLIGHT, 255))

    # Render White Tree ASCII art inside Ghostty
    col_map = {"1": SILVER_WHITE, "2": MOONLIGHT, "3": GOLD, "4": EMERALD, "5": CRIMSON, "6": MUTED}
    logo_lines = (REPO / "ascii" / "middle-earth-the-white-city.txt").read_text(encoding="utf-8").splitlines()
    y = gy0 + 52
    for line in logo_lines:
        x = gx0 + 24
        cur = STERLING
        i = 0
        while i < len(line):
            if line[i] == "$" and i + 1 < len(line) and line[i + 1] in col_map:
                cur = col_map[line[i + 1]]
                i += 2
                continue
            j = i
            while j < len(line) and not (line[j] == "$" and j + 1 < len(line) and line[j + 1] in col_map):
                j += 1
            seg = line[i:j]
            draw.text((x, y), seg, font=f_art, fill=(*cur, 255))
            x += draw.textlength(seg, font=f_art)
            i = j
        y += 21

    # PII-free Fastfetch telemetry column
    rx = gx0 + 486
    draw.text((rx, gy0 + 58), "MIDDLE EARTH", font=f_key, fill=(*SILVER_WHITE, 255))
    draw.text((rx + 126, gy0 + 58), "—", font=f_val, fill=(*MUTED, 255))
    draw.text((rx + 148, gy0 + 58), "THE WHITE CITY", font=f_key, fill=(*MOONLIGHT, 255))
    draw.text((rx + 300, gy0 + 58), "•  MINAS TIRITH", font=f_key, fill=(*GOLD, 255))
    draw.rectangle([rx, gy0 + 84, rx + 210, gy0 + 87], fill=(*SILVER_WHITE, 255))
    draw.rectangle([rx + 210, gy0 + 84, rx + 420, gy0 + 87], fill=(*MOONLIGHT, 255))
    draw.rectangle([rx + 420, gy0 + 84, rx + 540, gy0 + 87], fill=(*GOLD, 255))
    draw.rectangle([rx + 540, gy0 + 84, rx + 625, gy0 + 87], fill=(*MUTED, 255))

    ff_rows = [
        ("Steward ", "user@omarchy", SILVER_WHITE),
        ("Realm   ", "Omarchy 4.6+ (Arch Linux x86_64)", MOONLIGHT),
        ("Kernel  ", "Linux 6.18-arch1-1", STEEL),
        ("Watch   ", "14 hours, 30 mins", GOLD),
        ("Scrolls ", "974 (pacman)", SILVER_WHITE),
        ("Citadel ", "Hyprland (Wayland • Silver → Moonlight)", MOONLIGHT),
        ("Hall    ", "Ghostty (CarbonOLED #050608)", EMERALD),
        ("Script  ", "JetBrainsMono Nerd Font (11pt)", STERLING),
        ("Forge   ", "x86_64 Multi-Core Processor", SILVER_WHITE),
        ("Beacon  ", "Wayland DRM / Vulkan Graphics", MOONLIGHT),
        ("Lancet  ", "2880×1800 @ 60 Hz (16:10 OLED)", STEEL),
        ("Lore    ", "6.42 GiB / 32.00 GiB (20%)", GOLD),
        ("Vault   ", "71.8 GiB / 512.0 GiB (14%) — btrfs", CRIMSON),
    ]
    ry = gy0 + 102
    for k, v, kc in ff_rows:
        draw.text((rx, ry), f"◆ {k}", font=f_key, fill=(*kc, 255))
        draw.text((rx + 114, ry), v, font=f_val, fill=(*STERLING, 255))
        ry += 28

    draw.line([(rx, ry + 8), (rx + 625, ry + 8)], fill=(*RAISED, 255), width=1)
    row1 = [BG, CRIMSON, EMERALD, GOLD, MOONLIGHT, AMETHYST, STEEL, STERLING]
    row2 = [MUTED, BRIGHT_CRIMSON, BRIGHT_EMERALD, TORCH, (186, 230, 253), (196, 181, 253), MARBLE, SILVER_WHITE]
    for idx in range(8):
        draw.rectangle([rx + idx * 36, ry + 20, rx + idx * 36 + 26, ry + 36], fill=(*row1[idx], 255), outline=(*RAISED, 255), width=1)
        draw.rectangle([rx + idx * 36, ry + 42, rx + idx * 36 + 26, ry + 58], fill=(*row2[idx], 255), outline=(*RAISED, 255), width=1)

    # 3. Floating Palette Matrix Card on Lower-Right
    px0, py0, px1, py1 = 1090, 698, 1856, 1138
    sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh2).rectangle([px0 + 8, py0 + 12, px1 + 8, py1 + 12], fill=(0, 0, 0, 195))
    sh2 = sh2.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(sh2)

    draw = ImageDraw.Draw(img)
    draw.rectangle([px0, py0, px1, py1], fill=(*BG, 244), outline=(*RAISED, 255), width=2)
    draw.rectangle([px0, py0, px1, py0 + 36], fill=(*PANEL, 255))
    draw.line([(px0, py0 + 36), (px1, py0 + 36)], fill=(*MOONLIGHT, 140), width=1)
    draw.text((px0 + 18, py0 + 10), "◆  THE WHITE CITY // MOONLIT MARBLE PALETTE MATRIX", font=f_sm_b, fill=(*SILVER_WHITE, 255))

    matrix = [
        (BG,           "#050608", "CarbonOLED Black"),
        (PANEL,        "#0E1117", "Minas Tirith Shadow"),
        (SILVER_WHITE, "#F8FAFC", "Sterling Silver / Tree"),
        (STERLING,     "#E2E8F0", "White Marble Ink"),
        (MOONLIGHT,    "#7DD3FC", "Moonlight / Andúril"),
        (STEEL,        "#94A3B8", "Steel Silver"),
        (GOLD,         "#D4AF37", "Gondor Gold (Sparse)"),
        (TORCH,        "#FBBF24", "Torchlight Warning"),
        (EMERALD,      "#10B981", "Ithilien Emerald"),
        (CRIMSON,      "#DC2626", "Mordor Crimson"),
    ]
    for idx, (col, hx, desc) in enumerate(matrix):
        col_i = idx // 5
        row_i = idx % 5
        cx_i = px0 + 24 + col_i * 356
        cy_i = py0 + 58 + row_i * 68
        draw.rounded_rectangle([cx_i, cy_i, cx_i + 30, cy_i + 30], radius=4, fill=(*col, 255), outline=(*MUTED, 165), width=1)
        draw.text((cx_i + 44, cy_i - 2), hx, font=f_sm_b, fill=(*(MOONLIGHT if col in (BG, PANEL) else col), 255))
        draw.text((cx_i + 44, cy_i + 18), desc, font=f_sm_r, fill=(*STERLING, 232))

    out_png = REPO / "preview.png"
    img.convert("RGB").save(out_png, format="PNG", optimize=True)
    print(f"Rendered {out_png} ({W}x{H}, {out_png.stat().st_size // 1024} KiB)")


def render_launcher_menu_preview(mono_b: str, mono_r: str) -> None:
    """Render clean PII-free Application Launcher (Walker), Context Menu & Notification Toast."""
    W, H = 1600, 1000
    with Image.open(BGS / "34-minas-tirith-the-white-city.webp") as bg:
        img = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)

    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 136)))
    draw = ImageDraw.Draw(img)
    f_hdr = ImageFont.truetype(mono_b, 15)
    f_inp = ImageFont.truetype(mono_r, 19)
    f_item_b = ImageFont.truetype(mono_b, 16)
    f_item_r = ImageFont.truetype(mono_r, 15)
    f_sub = ImageFont.truetype(mono_r, 13)

    # Left-Center: Application Launcher (Walker)
    lx0, ly0, lx1, ly1 = 156, 158, 926, 822
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([lx0 + 10, ly0 + 14, lx1 + 10, ly1 + 14], radius=8, fill=(0, 0, 0, 215))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(sh)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([lx0, ly0, lx1, ly1], radius=8, fill=(*BG, 248), outline=(*STERLING, 240), width=2)
    draw_gradient_bar(img, lx0 + 2, ly0, lx1 - 2, ly0 + 3, SILVER_WHITE, MOONLIGHT, GOLD)
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([lx0 + 22, ly0 + 24, lx1 - 22, ly0 + 78], radius=5, fill=(*PANEL, 255), outline=(*MOONLIGHT, 210), width=1)
    draw.text((lx0 + 42, ly0 + 40), "   Search Middle-earth apps, files, commands...", font=f_inp, fill=(*MUTED, 255))
    draw.text((lx1 - 160, ly0 + 44), "OMARCHY 4.6+", font=f_sub, fill=(*MOONLIGHT, 230))

    apps = [
        ("", "Ghostty Terminal",      "CarbonOLED GPU Terminal Emulator",      True),
        ("", "Neovim",                "Modal Editor • Moonlit Marble Palette", False),
        ("󰖟", "Chromium Browser",      "Themed Chrome Frame (#050608)",         False),
        ("󰨇", "btop++ System Monitor", "Silver / Moonlight / Gold Telemetry",   False),
        ("󰉋", "Strata File Manager",   "Omarchy Native Palette Sync",           False),
        ("󰒓", "Omarchy Theme Picker",  "36 Gondor Lancet & Framed Wall Plates", False),
        ("󰌾", "Lockscreen Explorer",   "WhiteCityMoonlight & MinasTirithGold",  False),
        ("󰍹", "Screensaver Preview",   "White Tree of Gondor ASCII Emblem",     False),
    ]
    ay = ly0 + 98
    for icon, name, desc, selected in apps:
        if selected:
            draw.rounded_rectangle([lx0 + 22, ay, lx1 - 22, ay + 62], radius=5, fill=(*SEL_STEEL, 246), outline=(*MOONLIGHT, 245), width=1)
            draw.rectangle([lx0 + 22, ay + 6, lx0 + 26, ay + 56], fill=(*SILVER_WHITE, 255))
            draw.text((lx0 + 44, ay + 12), f"{icon}   {name}", font=f_item_b, fill=(*SILVER_WHITE, 255))
            draw.text((lx0 + 82, ay + 36), desc, font=f_sub, fill=(*MOONLIGHT, 255))
        else:
            draw.text((lx0 + 44, ay + 12), f"{icon}   {name}", font=f_item_r, fill=(*STERLING, 240))
            draw.text((lx0 + 82, ay + 36), desc, font=f_sub, fill=(*MUTED, 240))
        ay += 67

    draw.line([(lx0 + 22, ly1 - 44), (lx1 - 22, ly1 - 44)], fill=(*RAISED, 255), width=1)
    draw.text((lx0 + 28, ly1 - 32), "Enter Launch    ↑↓ Navigate    Esc Close", font=f_sub, fill=(*MUTED, 255))
    draw.text((lx1 - 178, ly1 - 32), "THE WHITE CITY", font=f_sub, fill=(*MOONLIGHT, 235))

    # Right Side: Omarchy Menu + Mako Notification Toast
    mx0, my0, mx1, my1 = 988, 210, 1444, 622
    sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh2).rounded_rectangle([mx0 + 10, my0 + 14, mx1 + 10, my1 + 14], radius=8, fill=(0, 0, 0, 215))
    sh2 = sh2.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(sh2)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([mx0, my0, mx1, my1], radius=8, fill=(*BG, 248), outline=(*STEEL, 240), width=2)
    draw.text((mx0 + 24, my0 + 20), "◆  OMARCHY MENU", font=f_hdr, fill=(*SILVER_WHITE, 255))
    draw.line([(mx0 + 20, my0 + 48), (mx1 - 20, my0 + 48)], fill=(*RAISED, 255), width=1)

    menu_items = [
        ("󰏘", "Appearance & Themes",    True),
        ("󰸉", "Next Wallpaper (36)",    False),
        ("󰌾", "Lock Screen (QML)",      False),
        ("󰔎", "Toggle Screensaver",     False),
        ("󰃠", "Display & Night Light",  False),
        ("󰐥", "System Power",           False),
    ]
    my = my0 + 64
    for icon, label, active in menu_items:
        if active:
            draw.rounded_rectangle([mx0 + 18, my, mx1 - 18, my + 48], radius=5, fill=(*SEL_STEEL, 248), outline=(*GOLD, 225), width=1)
            draw.text((mx0 + 36, my + 14), f"{icon}   {label}", font=f_item_b, fill=(*SILVER_WHITE, 255))
            draw.text((mx1 - 44, my + 14), "›", font=f_item_b, fill=(*GOLD, 255))
        else:
            draw.text((mx0 + 36, my + 14), f"{icon}   {label}", font=f_item_r, fill=(*STERLING, 235))
        my += 54

    # Notification Toast Preview
    nx0, ny0, nx1, ny1 = 988, 666, 1444, 822
    draw.rounded_rectangle([nx0, ny0, nx1, ny1], radius=8, fill=(*PANEL, 250), outline=(*MOONLIGHT, 240), width=2)
    draw.rectangle([nx0, ny0 + 10, nx0 + 4, ny1 - 10], fill=(*GOLD, 255))
    draw.text((nx0 + 24, ny0 + 22), "◆  THEME ACTIVATED", font=f_hdr, fill=(*SILVER_WHITE, 255))
    draw.text((nx0 + 24, ny0 + 52), "Middle Earth - The White City", font=f_item_b, fill=(*MOONLIGHT, 255))
    draw.text((nx0 + 24, ny0 + 80), "36 OLED plates • Anduril dual cursors", font=f_sub, fill=(*STEEL, 255))
    draw.rounded_rectangle([nx0 + 24, ny0 + 114, nx1 - 24, ny0 + 120], radius=3, fill=(*RAISED, 255))
    draw.rounded_rectangle([nx0 + 24, ny0 + 114, nx0 + 290, ny0 + 120], radius=3, fill=(*GOLD, 255))
    draw.rounded_rectangle([nx1 - 98, ny0 + 20, nx1 - 22, ny0 + 42], radius=3, fill=(*EMERALD, 255))
    draw.text((nx1 - 84, ny0 + 24), "GONDOR", font=f_sub, fill=(*OLED_BLACK, 255))

    out_p = ASSETS / "launcher-menu-preview.webp"
    img.convert("RGB").save(out_p, format="WEBP", quality=88, method=6)
    print(f"Rendered {out_p} ({W}x{H}, {out_p.stat().st_size // 1024} KiB)")


def render_lockscreen_mockups(gondor: str, mono_b: str, mono_r: str) -> None:
    """Render 100% PII-free mockups of WhiteCityMoonlight.qml and MinasTirithGold.qml."""
    W, H = 1280, 800
    f_clock = ImageFont.truetype(gondor, 112)
    f_clock_sm = ImageFont.truetype(gondor, 80)
    f_mono_b = ImageFont.truetype(mono_b, 14)
    f_mono_r = ImageFont.truetype(mono_r, 15)

    # 1. WhiteCityMoonlight.qml over Plate 30 (Light of the Elves — zero PII)
    with Image.open(ASSETS / "preview-30-light-of-the-elves.webp") as bg:
        im1 = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    im1.alpha_composite(Image.new("RGBA", (W, H), (5, 6, 8, 128)))

    stars_svg = []
    for s in range(7):
        ang = math.radians(-150 + s * 20)
        sx = 640 + math.cos(ang) * 44
        sy = 152 + math.sin(ang) * 28
        sz = 5.4 if s == 3 else 3.6
        stars_svg.append(
            f'<polygon points="{sx:.1f},{sy - sz:.1f} {sx + sz * 0.32:.1f},{sy - sz * 0.32:.1f} '
            f'{sx + sz:.1f},{sy:.1f} {sx + sz * 0.32:.1f},{sy + sz * 0.32:.1f} '
            f'{sx:.1f},{sy + sz:.1f} {sx - sz * 0.32:.1f},{sy + sz * 0.32:.1f} '
            f'{sx - sz:.1f},{sy:.1f} {sx - sz * 0.32:.1f},{sy - sz * 0.32:.1f}" fill="#F8FAFC" fill-opacity="0.90"/>'
        )

    arch_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="800" viewBox="0 0 1280 800">
      <defs>
        <radialGradient id="mHalo" cx="50%" cy="46%" r="48%">
          <stop offset="0%" stop-color="#E2E8F0" stop-opacity="0.22"/>
          <stop offset="52%" stop-color="#7DD3FC" stop-opacity="0.10"/>
          <stop offset="100%" stop-color="#050608" stop-opacity="0.0"/>
        </radialGradient>
        <linearGradient id="mRim" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#F8FAFC"/>
          <stop offset="50%" stop-color="#CBD5E1"/>
          <stop offset="100%" stop-color="#7DD3FC"/>
        </linearGradient>
      </defs>
      <ellipse cx="640" cy="310" rx="345" ry="245" fill="url(#mHalo)"/>
      <path d="M 352,508 L 352,222 Q 352,120 640,74 Q 928,120 928,222 L 928,508 Z" fill="#050608" fill-opacity="0.91" stroke="#475569" stroke-width="6"/>
      <path d="M 362,502 L 362,224 Q 362,130 640,86 Q 918,130 918,224 L 918,502 Z" fill="none" stroke="url(#mRim)" stroke-width="2.2"/>
      <!-- Subtle White Tree Watermark -->
      <g stroke="#F8FAFC" stroke-opacity="0.11" stroke-linecap="round" fill="none">
        <line x1="640" y1="484" x2="640" y2="196" stroke-width="5"/>
        <path d="M 640,340 Q 568,322 512,262 M 640,340 Q 712,322 768,262" stroke-width="3"/>
        <path d="M 640,296 Q 586,274 544,226 M 640,296 Q 694,274 736,226" stroke-width="2.5"/>
        <path d="M 640,256 Q 602,234 576,196 M 640,256 Q 678,234 704,196" stroke-width="2"/>
      </g>
      {"".join(stars_svg)}
      <polygon points="640,63 646,74 640,85 634,74" fill="#F8FAFC"/>
      <rect x="342" y="504" width="596" height="8" rx="1.5" fill="#0E1117" stroke="#CBD5E1" stroke-opacity="0.62" stroke-width="1.2"/>
    </svg>"""
    im1.alpha_composite(render_svg(arch_svg, W, H))
    d1 = ImageDraw.Draw(im1)

    ey = "◆  MIDDLE EARTH  —  THE WHITE CITY  ◆"
    d1.text((W // 2 - d1.textlength(ey, font=f_mono_b) / 2, 198), ey, font=f_mono_b, fill=(*MARBLE, 255))
    t_str = "21:42"
    d1.text((W // 2 - d1.textlength(t_str, font=f_clock) / 2, 240), t_str, font=f_clock, fill=(*SILVER_WHITE, 255))
    d1.rectangle([W // 2 - 86, 376, W // 2, 379], fill=(*SILVER_WHITE, 255))
    d1.rectangle([W // 2 + 6, 376, W // 2 + 54, 379], fill=(*MOONLIGHT, 255))
    d1.rectangle([W // 2 + 60, 376, W // 2 + 92, 379], fill=(*STEEL, 255))
    dt = "WEDNESDAY  •  MAR 25, 3019"
    d1.text((W // 2 - d1.textlength(dt, font=f_mono_r) / 2, 398), dt, font=f_mono_r, fill=(*STERLING, 255))
    wt = "MINAS TIRITH  •  CLEAR MOONLIGHT"
    d1.text((W // 2 - d1.textlength(wt, font=f_mono_b) / 2, 430), wt, font=f_mono_b, fill=(*MOONLIGHT, 255))

    d1.rounded_rectangle([W // 2 - 190, 548, W // 2 + 190, 596], radius=4, fill=(14, 17, 23, 245), outline=(*MOONLIGHT, 255), width=2)
    ph = "MELLON // PASSCODE"
    d1.text((W // 2 - d1.textlength(ph, font=f_mono_r) / 2, 563), ph, font=f_mono_r, fill=(*MUTED, 255))
    ft = "USER  •  MINAS TIRITH"
    d1.text((W // 2 - d1.textlength(ft, font=f_mono_b) / 2, 616), ft, font=f_mono_b, fill=(*MUTED, 230))
    im1.convert("RGB").save(ASSETS / "lockscreen-white-city-moonlight.webp", format="WEBP", quality=86, method=6)

    # 2. MinasTirithGold.qml over Plate 35 (Battle of the Pelennor Fields — zero text collision)
    with Image.open(ASSETS / "preview-35-battle-of-the-pelennor-fields.webp") as bg:
        im2 = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    im2.alpha_composite(Image.new("RGBA", (W, H), (5, 6, 8, 56)))
    d2 = ImageDraw.Draw(im2)

    cx0, cy0, cx1, cy1 = 54, 344, 496, 684
    d2.rounded_rectangle([cx0, cy0, cx1, cy1], radius=4, fill=(5, 6, 8, 240), outline=(45, 42, 34, 255), width=2)
    d2.rectangle([cx0, cy0, cx0 + 5, cy0 + 180], fill=(*SILVER_WHITE, 255))
    d2.rectangle([cx0, cy0 + 180, cx0 + 5, cy0 + 282], fill=(*GOLD, 255))
    d2.rectangle([cx0, cy0 + 282, cx0 + 5, cy1], fill=(*MOONLIGHT, 255))

    crest_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="44" height="44" viewBox="0 0 44 44">
      <path d="M 22,3 Q 38,10 38,22 L 38,33 L 22,41 L 6,33 L 6,22 Q 6,10 22,3 Z" fill="#0E1117" stroke="#D4AF37" stroke-width="1.8"/>
      <line x1="22" y1="33" x2="22" y2="17" stroke="#F8FAFC" stroke-width="1.6" stroke-linecap="round"/>
      <path d="M 22,26 Q 17,23 14,19 M 22,26 Q 27,23 30,19 M 22,22 Q 19,18 17,15 M 22,22 Q 25,18 27,15" fill="none" stroke="#E2E8F0" stroke-width="1.3" stroke-linecap="round"/>
      <polygon points="22,8 24.4,11.2 22,14.4 19.6,11.2" fill="#D4AF37"/>
    </svg>"""
    im2.alpha_composite(render_svg(crest_svg, 44, 44), (cx0 + 24, cy0 + 22))
    d2 = ImageDraw.Draw(im2)

    d2.text((cx0 + 80, cy0 + 26), "MINAS TIRITH  //  THE WHITE TOWER", font=f_mono_b, fill=(*GOLD, 255))
    d2.text((cx0 + 80, cy0 + 48), "MIDDLE EARTH  •  THE WHITE CITY", font=f_mono_r, fill=(*STERLING, 255))
    d2.text((cx0 + 26, cy0 + 84), "21:42", font=f_clock_sm, fill=(*SILVER_WHITE, 255))
    d2.rectangle([cx0 + 26, cy0 + 174, cx0 + 138, cy0 + 177], fill=(*GOLD, 255))
    d2.rectangle([cx0 + 144, cy0 + 174, cx0 + 190, cy0 + 177], fill=(*STERLING, 255))
    d2.rectangle([cx0 + 196, cy0 + 174, cx0 + 220, cy0 + 177], fill=(*MOONLIGHT, 255))
    d2.text((cx0 + 26, cy0 + 192), "WED  •  25 MAR 3019", font=f_mono_r, fill=(*STERLING, 255))
    d2.text((cx0 + 26, cy0 + 216), "CITADEL WATCH  •  CLEAR SKIES", font=f_mono_b, fill=(*GOLD, 255))
    d2.rounded_rectangle([cx0 + 26, cy0 + 248, cx1 - 24, cy0 + 290], radius=4, fill=(14, 17, 23, 245), outline=(*GOLD, 255), width=2)
    d2.text((cx0 + 42, cy0 + 261), "SPEAK FRIEND // PASSCODE", font=f_mono_r, fill=(*MUTED, 255))
    d2.text((cx0 + 26, cy0 + 306), "USER  •  OMARCHY LOCKSCREEN EXPLORER", font=f_mono_b, fill=(*MUTED, 230))
    im2.convert("RGB").save(ASSETS / "lockscreen-minas-tirith-gold.webp", format="WEBP", quality=86, method=6)
    print("Rendered WhiteCityMoonlight & MinasTirithGold PII-free lockscreen previews.")


def render_fastfetch_and_screensaver(mono_b: str, mono_r: str) -> None:
    """Render 100% PII-free Ghostty Fastfetch (`user@omarchy`) and White Tree Screensaver previews."""
    W, H = 1360, 620
    im = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle([16, 16, W - 16, H - 16], radius=8, fill=BG, outline=STERLING, width=2)
    draw.rectangle([18, 18, W - 18, 52], fill=PANEL)
    draw.ellipse([34, 29, 46, 41], fill=CRIMSON)
    draw.ellipse([56, 29, 68, 41], fill=GOLD)
    draw.ellipse([78, 29, 90, 41], fill=EMERALD)
    f_bar = ImageFont.truetype(mono_b, 14)
    f_art = ImageFont.truetype(mono_r, 17)
    f_key = ImageFont.truetype(mono_b, 17)
    f_val = ImageFont.truetype(mono_r, 17)
    draw.text((110, 27), "ghostty  //  user@omarchy:~ — fastfetch", font=f_bar, fill=STEEL)

    col_map = {"1": SILVER_WHITE, "2": MOONLIGHT, "3": GOLD, "4": EMERALD, "5": CRIMSON, "6": MUTED}
    logo_lines = (REPO / "ascii" / "middle-earth-the-white-city.txt").read_text(encoding="utf-8").splitlines()
    y = 70
    for line in logo_lines:
        x = 40
        cur = STERLING
        i = 0
        while i < len(line):
            if line[i] == "$" and i + 1 < len(line) and line[i + 1] in col_map:
                cur = col_map[line[i + 1]]
                i += 2
                continue
            j = i
            while j < len(line) and not (line[j] == "$" and j + 1 < len(line) and line[j + 1] in col_map):
                j += 1
            seg = line[i:j]
            draw.text((x, y), seg, font=f_art, fill=cur)
            x += draw.textlength(seg, font=f_art)
            i = j
        y += 22

    rx = 524
    draw.text((rx, 84), "MIDDLE EARTH", font=f_key, fill=SILVER_WHITE)
    draw.text((rx + 144, 84), "—", font=f_val, fill=MUTED)
    draw.text((rx + 168, 84), "THE WHITE CITY", font=f_key, fill=MOONLIGHT)
    draw.text((rx + 338, 84), "• MINAS TIRITH", font=f_key, fill=GOLD)
    draw.rectangle([rx, 114, rx + 230, 117], fill=SILVER_WHITE)
    draw.rectangle([rx + 230, 114, rx + 460, 117], fill=MOONLIGHT)
    draw.rectangle([rx + 460, 114, rx + 600, 117], fill=GOLD)
    draw.rectangle([rx + 600, 114, rx + 700, 117], fill=MUTED)

    rows = [
        ("Steward ", "user@omarchy", SILVER_WHITE),
        ("Realm   ", "Omarchy 4.6+ (Arch Linux x86_64)", MOONLIGHT),
        ("Kernel  ", "Linux 6.18-arch1-1", STEEL),
        ("Watch   ", "14 hours, 30 mins", GOLD),
        ("Citadel ", "Hyprland (Wayland)", MOONLIGHT),
        ("Hall    ", "Ghostty (CarbonOLED #050608)", EMERALD),
        ("Theme   ", "Middle Earth - The White City", SILVER_WHITE),
        ("Cursors ", "Anduril (24/32/48px + .hlc)", MOONLIGHT),
        ("Lancet  ", "2880×1800 @ 60 Hz OLED", STEEL),
        ("Palette ", "#050608 • #F8FAFC • #7DD3FC • #D4AF37", GOLD),
    ]
    ry = 136
    for k, v, kc in rows:
        draw.text((rx, ry), k, font=f_key, fill=kc)
        draw.text((rx + 110, ry), v, font=f_val, fill=STERLING)
        ry += 32

    draw.line([(rx, ry + 14), (rx + 700, ry + 14)], fill=MUTED, width=1)
    palette_dots = [BG, CRIMSON, EMERALD, GOLD, MOONLIGHT, AMETHYST, STEEL, SILVER_WHITE]
    for idx, c in enumerate(palette_dots):
        draw.rectangle([rx + idx * 36, ry + 32, rx + idx * 36 + 24, ry + 56], fill=c, outline=RAISED, width=1)

    im.save(ASSETS / "fastfetch-preview.webp", format="WEBP", quality=88, method=6)
    print(f"Rendered {ASSETS / 'fastfetch-preview.webp'}")

    # White Tree of Gondor Screensaver Preview
    SW, SH = 1280, 620
    sim = Image.new("RGB", (SW, SH), OLED_BLACK)
    sd = ImageDraw.Draw(sim)
    sd.rounded_rectangle([16, 16, SW - 16, SH - 16], radius=6, fill=BG, outline=RAISED, width=2)
    f_sc = ImageFont.truetype(mono_r, 22)
    sc_lines = (REPO / "screensaver" / "middle-earth-the-white-city.txt").read_text(encoding="utf-8").splitlines()
    sy = 64
    for idx, line in enumerate(sc_lines):
        col = SILVER_WHITE if idx in (1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14) else (MOONLIGHT if idx in (17, 18) else MUTED)
        tw = sd.textlength(line, font=f_sc)
        x_base = (SW - tw) / 2
        sd.text((x_base, sy), line, font=f_sc, fill=col)
        for token, tcol in [
            ("GONDOR", SILVER_WHITE),
            ("ANDÚRIL", MOONLIGHT),
            ("#F8FAFC", SILVER_WHITE),
            ("#7DD3FC", MOONLIGHT),
            ("#D4AF37", GOLD),
            ("#94A3B8", STEEL),
            ("#64748B", MUTED),
            ("◇", GOLD),
            ("◆", MOONLIGHT),
            ("▲", GOLD),
        ]:
            start = 0
            while True:
                pos = line.find(token, start)
                if pos == -1:
                    break
                px = x_base + sd.textlength(line[:pos], font=f_sc)
                sd.text((px, sy), token, font=f_sc, fill=tcol)
                start = pos + len(token)
        sy += 24

    sim.save(ASSETS / "screensaver-preview.webp", format="WEBP", quality=88, method=6)
    print(f"Rendered {ASSETS / 'screensaver-preview.webp'}")


def main() -> int:
    gondor, _, mono_b, mono_r = load_fonts()
    render_hero_png()
    render_desktop_preview_png(mono_b, mono_r)
    render_launcher_menu_preview(mono_b, mono_r)
    render_lockscreen_mockups(gondor, mono_b, mono_r)
    render_fastfetch_and_screensaver(mono_b, mono_r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
