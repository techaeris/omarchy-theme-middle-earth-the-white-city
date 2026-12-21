#!/usr/bin/env python3
"""Build the Anduril dual XCursor (24/32/48px), native SVG Hyprcursor (.hlc)
pack, and cursor contact sheet (`assets/cursor-preview.webp`) strictly inside
this repository (`cursors/Anduril/`).

Designed for "Middle Earth - The White City" (`middle-earth-the-white-city`):
  - Sharp sterling-silver (#F8FAFC / #E2E8F0 / #94A3B8) forged blade/arrow geometry
    inspired by Andúril, Flame of the West
  - Dark obsidian (#050608 / #0E1117) forged edges for razor visibility on both
    dark OLED and bright surfaces
  - Faint pale-blue (#7DD3FC) moonlight tip glow and central fuller gleam
  - Animated Wait / Progress Spinner: 8-frame rotating White City & Seven Stars
    orbital cycling Sterling Silver (#F8FAFC), Moonlight Blue (#7DD3FC), and
    sparse Gondor Gold (#D4AF37)
  - Full 24-shape XCursor + Hyprcursor set with complete X11/Wayland symlinks
    (94 entries total), `index.theme`, and `manifest.hl`
  - Strict permissions (`0755` dirs, `0644` files) and built-in binary/zip
    integrity verification.

Run with:
  uv run --with pillow python3 cursors/build-cursors.py
"""

from __future__ import annotations

import math
import os
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

THEME_NAME = "Anduril"
THEME_COMMENT = "Anduril — Middle Earth - The White City sterling-silver blade pointer with dark obsidian edges, #7DD3FC moonlight tip glow & 8-frame Gondor spinner"

# Moonlit Marble on CarbonOLED Palette
OLED_BLACK = "#000000"
CANVAS_BG = "#050608"
MINAS_SHADOW = "#0e1117"
CARVED_STONE = "#161b26"
STERLING_WHITE = "#f8fafc"
SILVER_MARBLE = "#e2e8f0"
PALE_MARBLE = "#cbd5e1"
STEEL_SILVER = "#94a3b8"
MUTED_STONE = "#64748b"
MOONLIGHT_BLUE = "#7dd3fc"
MOONLIGHT_SOFT = "#bae6fd"
GONDOR_GOLD = "#d4af37"
TORCH_GOLD = "#fbbf24"
ITHILIEN_EMERALD = "#10b981"
MORDOR_CRIMSON = "#dc2626"
BRIGHT_CRIMSON = "#ef4444"

SIZES = (24, 32, 48)
FRAME_DELAY_MS = 85

OVERRIDES: dict[str, list[str]] = {
    "alias": ["3085a0e285430894940527032f8b26df", "dnd-link", "link"],
    "all-resize": ["all-scroll", "fleur", "size_all"],
    "col-resize": ["split_h"],
    "context-menu": ["dnd-ask"],
    "copy": ["1081e37283d90000800003c07f3ef6bf", "dnd-copy"],
    "crosshair": ["cross", "cross_reverse", "diamond_cross", "tcross"],
    "default": ["X_cursor", "arrow", "dnd-move", "left_ptr", "move", "top_left_arrow"],
    "ew-resize": ["e-resize", "h_double_arrow", "left_side", "right_side", "sb_h_double_arrow", "size_hor", "w-resize"],
    "grab": ["hand1", "openhand"],
    "grabbing": ["closedhand", "dnd-none"],
    "help": ["d9ce0ab605698f320427677b458ad60b", "question_arrow", "whats_this"],
    "nesw-resize": ["bottom_left_corner", "fd_double_arrow", "ne-resize", "size_bdiag", "sw-resize", "top_right_corner"],
    "not-allowed": ["03b6e0fcb3499374a867c041f52298f0", "crossed_circle", "forbidden", "no-drop"],
    "ns-resize": ["bottom_side", "n-resize", "s-resize", "sb_v_double_arrow", "size_ver", "top_side", "v_double_arrow"],
    "nwse-resize": ["bd_double_arrow", "bottom_right_corner", "nw-resize", "se-resize", "size_fdiag", "top_left_corner"],
    "pointer": ["9d800788f1b08800ae810202380a0822", "e29285e634086352946a0e7090d73106", "hand", "hand2", "pointing_hand"],
    "progress": ["08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599", "half-busy", "left_ptr_watch"],
    "row-resize": ["split_v"],
    "text": ["ibeam", "xterm"],
    "wait": ["watch"],
}

HOTSPOTS: dict[str, tuple[float, float]] = {
    "default": (3.0, 2.5),
    "pointer": (11.0, 3.0),
    "text": (16.0, 16.0),
    "vertical-text": (16.0, 16.0),
    "crosshair": (16.0, 16.0),
    "cell": (16.0, 16.0),
    "grab": (16.0, 14.0),
    "grabbing": (16.0, 15.0),
    "all-resize": (16.0, 16.0),
    "ew-resize": (16.0, 16.0),
    "ns-resize": (16.0, 16.0),
    "nwse-resize": (16.0, 16.0),
    "nesw-resize": (16.0, 16.0),
    "col-resize": (16.0, 16.0),
    "row-resize": (16.0, 16.0),
    "not-allowed": (16.0, 16.0),
    "help": (3.0, 2.5),
    "context-menu": (3.0, 2.5),
    "copy": (3.0, 2.5),
    "alias": (3.0, 2.5),
    "zoom-in": (14.0, 14.0),
    "zoom-out": (14.0, 14.0),
    "wait": (16.0, 16.0),
    "progress": (3.0, 2.5),
}


def svg_wrap(body: str) -> str:
    """Clean, filter-free SVG compatible with both librsvg and Hyprcursor."""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
        "  <defs>\n"
        '    <linearGradient id="sterlingBlade" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{STERLING_WHITE}"/>\n'
        f'      <stop offset="48%" stop-color="{SILVER_MARBLE}"/>\n'
        f'      <stop offset="100%" stop-color="{STEEL_SILVER}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="bladeShadow" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{PALE_MARBLE}"/>\n'
        f'      <stop offset="100%" stop-color="{MUTED_STONE}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="obsidianCore" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{CARVED_STONE}"/>\n'
        f'      <stop offset="50%" stop-color="{MINAS_SHADOW}"/>\n'
        f'      <stop offset="100%" stop-color="{CANVAS_BG}"/>\n'
        "    </linearGradient>\n"
        '    <radialGradient id="tipGlow" cx="50%" cy="50%" r="50%">\n'
        f'      <stop offset="0%" stop-color="{MOONLIGHT_BLUE}" stop-opacity="0.72"/>\n'
        f'      <stop offset="55%" stop-color="{MOONLIGHT_BLUE}" stop-opacity="0.22"/>\n'
        f'      <stop offset="100%" stop-color="{MOONLIGHT_BLUE}" stop-opacity="0.0"/>\n'
        "    </radialGradient>\n"
        "  </defs>\n"
        f"{body}\n"
        "</svg>\n"
    )


def anduril_pointer(scale: float = 1.0) -> str:
    """Anduril blade pointer:
    - Faint pale-blue (#7DD3FC) moonlight tip glow
    - Crisp faceted sterling-silver (#F8FAFC -> #E2E8F0 -> #94A3B8) arrow/blade body
    - Sharp dark obsidian (#050608) outer edge outline & bevel ridge
    - Pale moonlight-blue fuller line & subtle crossguard detail near pommel
    """
    tf = f' transform="scale({scale:.3f})"' if scale != 1.0 else ""
    pts = "3.0,2.5 5.4,24.6 10.7,18.9 15.2,28.4 18.0,27.0 13.6,17.6 22.3,15.4"
    # Left bright bevel facet & right shaded silver facet for forged sword relief
    left_facet = "3.0,2.5 5.4,24.6 10.7,18.9 10.9,14.8"
    right_facet = "3.0,2.5 10.9,14.8 13.6,17.6 22.3,15.4"
    return (
        f"  <g{tf}>\n"
        # Faint pale-blue (#7DD3FC) moonlight tip glow
        f'    <circle cx="3.2" cy="2.7" r="3.6" fill="url(#tipGlow)"/>\n'
        # Soft obsidian drop shadow
        f'    <polygon points="{pts}" transform="translate(0.9, 1.1)" fill="{OLED_BLACK}" fill-opacity="0.80"/>\n'
        # Dark obsidian forged outer edge
        f'    <polygon points="{pts}" fill="{CANVAS_BG}" stroke="{CANVAS_BG}" stroke-width="2.6" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Sterling-silver blade fill
        f'    <polygon points="{pts}" fill="url(#sterlingBlade)" stroke="{MINAS_SHADOW}" stroke-width="0.9" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Forged dual-bevel facets (bright silver left, cool steel right)
        f'    <polygon points="{left_facet}" fill="{STERLING_WHITE}" fill-opacity="0.72"/>\n'
        f'    <polygon points="{right_facet}" fill="url(#bladeShadow)" fill-opacity="0.48"/>\n'
        # Dark obsidian inner pommel stem & crossguard accents
        f'    <line x1="12.6" y1="19.5" x2="16.1" y2="26.8" stroke="{MINAS_SHADOW}" stroke-width="1.65" stroke-linecap="round"/>\n'
        f'    <line x1="11.2" y1="18.8" x2="14.5" y2="17.2" stroke="{GONDOR_GOLD}" stroke-width="1.30" stroke-linecap="round"/>\n'
        # Luminous Andúril pale-blue fuller & tip gleam
        f'    <line x1="4.4" y1="4.4" x2="10.8" y2="14.4" stroke="{MOONLIGHT_BLUE}" stroke-width="1.35" stroke-linecap="round"/>\n'
        f'    <polygon points="3.0,2.5 6.0,4.5 4.4,6.0" fill="{MOONLIGHT_BLUE}"/>\n'
        "  </g>"
    )


def gondor_orbital_spinner_svg(cx: float, cy: float, r: float, frame_idx: int) -> str:
    """1 of 8 frames of a rotating White City & Seven Stars orbital spinner
    cycling Sterling Silver (#F8FAFC), Moonlight Blue (#7DD3FC), and sparse
    Gondor Gold (#D4AF37)."""
    angle = frame_idx * 45.0
    orbit_ang = math.radians(angle - 90.0)
    ex = cx + r * math.cos(orbit_ang)
    ey = cy + r * math.sin(orbit_ang)

    def arc_path(rad: float, deg0: float, deg1: float) -> str:
        a0, a1 = math.radians(deg0), math.radians(deg1)
        x0, y0 = cx + rad * math.cos(a0), cy + rad * math.sin(a0)
        x1, y1 = cx + rad * math.cos(a1), cy + rad * math.sin(a1)
        large = 1 if (deg1 - deg0) > 180 else 0
        return f"M {x0:.2f},{y0:.2f} A {rad:.2f},{rad:.2f} 0 {large},1 {x1:.2f},{y1:.2f}"

    arc_silver = arc_path(r, angle - 85.0, angle + 65.0)
    arc_moon = arc_path(r, angle + 85.0, angle + 205.0)
    arc_gold = arc_path(r, angle + 225.0, angle + 265.0)

    # Central 4-point Star of Gondor
    sr = r * 0.44
    star_pts = (
        f"{cx:.2f},{cy - sr:.2f} {cx + sr * 0.34:.2f},{cy - sr * 0.34:.2f} "
        f"{cx + sr:.2f},{cy:.2f} {cx + sr * 0.34:.2f},{cy + sr * 0.34:.2f} "
        f"{cx:.2f},{cy + sr:.2f} {cx - sr * 0.34:.2f},{cy + sr * 0.34:.2f} "
        f"{cx - sr:.2f},{cy:.2f} {cx - sr * 0.34:.2f},{cy - sr * 0.34:.2f}"
    )

    return (
        "  <g>\n"
        f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r + 2.1:.2f}" fill="{CANVAS_BG}" fill-opacity="0.96" stroke="{STEEL_SILVER}" stroke-width="1.05"/>\n'
        f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{CARVED_STONE}" stroke-width="1.35"/>\n'
        f'    <path d="{arc_silver}" fill="none" stroke="{STERLING_WHITE}" stroke-width="2.35" stroke-linecap="round"/>\n'
        f'    <path d="{arc_moon}" fill="none" stroke="{MOONLIGHT_BLUE}" stroke-width="2.15" stroke-linecap="round"/>\n'
        f'    <path d="{arc_gold}" fill="none" stroke="{GONDOR_GOLD}" stroke-width="1.95" stroke-linecap="round"/>\n'
        f'    <polygon points="{star_pts}" fill="{STERLING_WHITE}" stroke="{CANVAS_BG}" stroke-width="0.6"/>\n'
        f'    <circle cx="{ex:.2f}" cy="{ey:.2f}" r="{max(1.5, r * 0.19):.2f}" fill="{MOONLIGHT_BLUE}" stroke="{CANVAS_BG}" stroke-width="0.65"/>\n'
        "  </g>"
    )


def arrow_double_svg(angle_deg: float, accent: str = MOONLIGHT_BLUE) -> str:
    return (
        f'  <g transform="rotate({angle_deg} 16 16)">\n'
        f'    <path d="M 3.2,16 L 10.6,10.2 L 10.6,13.6 L 21.4,13.6 L 21.4,10.2 L 28.8,16 L 21.4,21.8 L 21.4,18.4 L 10.6,18.4 L 10.6,21.8 Z" '
        f'fill="url(#sterlingBlade)" stroke="{CANVAS_BG}" stroke-width="2.0" stroke-linejoin="miter"/>\n'
        f'    <polygon points="16,13.4 18.6,16 16,18.6 13.4,16" fill="{accent}" stroke="{CANVAS_BG}" stroke-width="0.5"/>\n'
        "  </g>"
    )


def split_resize_svg(angle_deg: float) -> str:
    return (
        f'  <g transform="rotate({angle_deg} 16 16)">\n'
        f'    <rect x="14.3" y="4.5" width="3.4" height="23" rx="1.2" fill="{CANVAS_BG}" stroke="{MOONLIGHT_BLUE}" stroke-width="1.45"/>\n'
        f'    <polygon points="3.5,16 11,11 11,21" fill="url(#sterlingBlade)" stroke="{CANVAS_BG}" stroke-width="1.65" stroke-linejoin="miter"/>\n'
        f'    <polygon points="28.5,16 21,11 21,21" fill="url(#sterlingBlade)" stroke="{CANVAS_BG}" stroke-width="1.65" stroke-linejoin="miter"/>\n'
        "  </g>"
    )


def badge_on_pointer(badge_body: str) -> str:
    return anduril_pointer(0.84) + "\n" + badge_body


def build_svg_map() -> dict[str, list[str]]:
    svgs: dict[str, list[str]] = {}

    svgs["default"] = [svg_wrap(anduril_pointer())]

    # Silver-armored Gondor gauntlet pointing hand with obsidian edge & moonlight highlight
    svgs["pointer"] = [svg_wrap(
        f'  <circle cx="11.0" cy="3.4" r="3.1" fill="url(#tipGlow)"/>\n'
        f'  <path d="M 11,3.2 C 12.6,3.2 13.4,4.4 13.4,6 L 13.4,12.5 L 15.6,11.6 C 17,11.6 17.8,12.5 18,13.6 '
        f'L 20.1,12.9 C 21.5,12.9 22.4,13.8 22.5,15 L 24.4,14.8 C 25.6,15 26.3,16 26.3,17.4 L 25.7,22.8 '
        f'C 25.3,26.2 22.5,28.5 18.8,28.5 L 13.8,28.5 C 10.9,28.5 8.8,26.8 7.5,24.2 L 4.8,18.8 '
        f'C 4.1,17.3 4.8,15.8 6.3,15.5 C 7.5,15.3 8.4,16 9.1,17.2 L 9.1,6 C 9.1,4.4 9.7,3.2 11,3.2 Z" '
        f'fill="url(#sterlingBlade)" stroke="{CANVAS_BG}" stroke-width="2.1" stroke-linejoin="round"/>\n'
        f'  <line x1="11.2" y1="6.4" x2="11.2" y2="14.6" stroke="{MOONLIGHT_BLUE}" stroke-width="1.55" stroke-linecap="round"/>\n'
        f'  <line x1="12.2" y1="24.6" x2="21.4" y2="24.6" stroke="{MINAS_SHADOW}" stroke-width="1.75" stroke-linecap="round"/>\n'
        f'  <line x1="12.8" y1="23.2" x2="20.8" y2="23.2" stroke="{GONDOR_GOLD}" stroke-width="1.10" stroke-linecap="round"/>'
    )]

    # Forged silver serif I-beam text cursor
    svgs["text"] = [svg_wrap(
        f'  <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{CANVAS_BG}" stroke-width="5.2" stroke-linecap="round"/>\n'
        f'  <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{STERLING_WHITE}" stroke-width="2.1" stroke-linecap="round"/>\n'
        f'  <polygon points="16,13.4 18.6,16 16,18.6 13.4,16" fill="{MOONLIGHT_BLUE}" stroke="{CANVAS_BG}" stroke-width="0.5"/>'
    )]

    svgs["vertical-text"] = [svg_wrap(
        f'  <g transform="rotate(90 16 16)">\n'
        f'    <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{CANVAS_BG}" stroke-width="5.2" stroke-linecap="round"/>\n'
        f'    <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{STERLING_WHITE}" stroke-width="2.1" stroke-linecap="round"/>\n'
        f'    <polygon points="16,13.4 18.6,16 16,18.6 13.4,16" fill="{MOONLIGHT_BLUE}" stroke="{CANVAS_BG}" stroke-width="0.5"/>\n'
        "  </g>"
    )]

    # Star of Gondor precision crosshair
    svgs["crosshair"] = [svg_wrap(
        f'  <circle cx="16" cy="16" r="8.2" fill="none" stroke="{CANVAS_BG}" stroke-width="3.8"/>\n'
        f'  <circle cx="16" cy="16" r="8.2" fill="none" stroke="{STEEL_SILVER}" stroke-width="1.65"/>\n'
        f'  <path d="M 16,3.0 L 16,11.0 M 16,21.0 L 16,29.0 M 3.0,16 L 11.0,16 M 21.0,16 L 29.0,16" '
        f'stroke="{CANVAS_BG}" stroke-width="4.2" stroke-linecap="round"/>\n'
        f'  <path d="M 16,3.0 L 16,11.0 M 16,21.0 L 16,29.0 M 3.0,16 L 11.0,16 M 21.0,16 L 29.0,16" '
        f'stroke="{STERLING_WHITE}" stroke-width="1.85" stroke-linecap="round"/>\n'
        f'  <polygon points="16,13.5 18.5,16 16,18.5 13.5,16" fill="{MOONLIGHT_BLUE}"/>'
    )]

    svgs["cell"] = [svg_wrap(
        f'  <path d="M 13,4.5 H 19 V 13 H 27.5 V 19 H 19 V 27.5 H 13 V 19 H 4.5 V 13 H 13 Z" '
        f'fill="url(#sterlingBlade)" stroke="{CANVAS_BG}" stroke-width="1.95" stroke-linejoin="miter"/>\n'
        f'  <polygon points="16,13.5 18.5,16 16,18.5 13.5,16" fill="{MOONLIGHT_BLUE}"/>'
    )]

    svgs["grab"] = [svg_wrap(
        f'  <path d="M 10,12 L 10,7.5 C 10,6.3 12.2,6.3 12.2,7.5 L 12.2,12 L 13.8,6.5 C 13.8,5.3 16.2,5.3 16.2,6.5 '
        f'L 16.2,12 L 17.8,7.2 C 17.8,6 20.2,6 20.2,7.2 L 20.2,12.5 L 21.8,9.5 C 21.8,8.4 24,8.6 24,10 L 24,19 '
        f'C 24,23.5 21,26.8 16.5,26.8 L 13.5,26.8 C 9.8,26.8 7.5,24.2 6.8,20.5 L 5.8,14.8 C 5.6,13.4 7.6,12.6 8.6,14 Z" '
        f'fill="url(#sterlingBlade)" stroke="{CANVAS_BG}" stroke-width="2.0" stroke-linejoin="round"/>\n'
        f'  <line x1="11" y1="22.8" x2="20.5" y2="22.8" stroke="{MOONLIGHT_BLUE}" stroke-width="1.65" stroke-linecap="round"/>'
    )]

    svgs["grabbing"] = [svg_wrap(
        f'  <path d="M 8.5,14.5 C 8.5,11.2 11,10 13.2,11 C 14.5,9.8 17.5,9.8 18.8,11 C 21,10.2 23.5,11.6 23.5,14.5 '
        f'L 23.5,20 C 23.5,24.2 20.5,26.8 16.2,26.8 L 13.8,26.8 C 10,26.8 8,24 8,20 Z" '
        f'fill="url(#sterlingBlade)" stroke="{CANVAS_BG}" stroke-width="2.05" stroke-linejoin="round"/>\n'
        f'  <line x1="11.5" y1="22.4" x2="20" y2="22.4" stroke="{GONDOR_GOLD}" stroke-width="1.75" stroke-linecap="round"/>'
    )]

    svgs["all-resize"] = [svg_wrap(
        f'  <path d="M 16,3 L 20.5,8.5 H 17.8 V 14.2 H 23.5 V 11.5 L 29,16 L 23.5,20.5 V 17.8 H 17.8 V 23.5 H 20.5 '
        f'L 16,29 L 11.5,23.5 H 14.2 V 17.8 H 8.5 V 20.5 L 3,16 L 8.5,11.5 V 14.2 H 14.2 V 8.5 H 11.5 Z" '
        f'fill="url(#sterlingBlade)" stroke="{CANVAS_BG}" stroke-width="1.85" stroke-linejoin="miter"/>\n'
        f'  <circle cx="16" cy="16" r="2.3" fill="{MOONLIGHT_BLUE}"/>'
    )]

    svgs["ew-resize"] = [svg_wrap(arrow_double_svg(0, MOONLIGHT_BLUE))]
    svgs["ns-resize"] = [svg_wrap(arrow_double_svg(90, MOONLIGHT_BLUE))]
    svgs["nwse-resize"] = [svg_wrap(arrow_double_svg(45, GONDOR_GOLD))]
    svgs["nesw-resize"] = [svg_wrap(arrow_double_svg(-45, GONDOR_GOLD))]
    svgs["col-resize"] = [svg_wrap(split_resize_svg(0))]
    svgs["row-resize"] = [svg_wrap(split_resize_svg(90))]

    # Mordor Crimson forbidden ward with silver trim
    svgs["not-allowed"] = [svg_wrap(
        f'  <circle cx="16" cy="16" r="10.6" fill="{CANVAS_BG}" stroke="{STERLING_WHITE}" stroke-width="1.5"/>\n'
        f'  <circle cx="16" cy="16" r="8.4" fill="{MORDOR_CRIMSON}" stroke="{CANVAS_BG}" stroke-width="1.2"/>\n'
        f'  <circle cx="16" cy="16" r="6.2" fill="{CANVAS_BG}"/>\n'
        f'  <line x1="10.8" y1="10.8" x2="21.2" y2="21.2" stroke="{BRIGHT_CRIMSON}" stroke-width="2.4" stroke-linecap="round"/>'
    )]

    svgs["help"] = [svg_wrap(badge_on_pointer(
        f'  <circle cx="22.5" cy="23.5" r="6.4" fill="{CANVAS_BG}" stroke="{STERLING_WHITE}" stroke-width="1.6"/>\n'
        f'  <text x="22.5" y="27.2" text-anchor="middle" font-family="serif" font-weight="bold" font-size="11" fill="{MOONLIGHT_BLUE}">?</text>'
    ))]

    svgs["context-menu"] = [svg_wrap(badge_on_pointer(
        f'  <rect x="17" y="18.2" width="11.5" height="10.5" rx="1.4" fill="{CANVAS_BG}" stroke="{STERLING_WHITE}" stroke-width="1.45"/>\n'
        f'  <line x1="19.5" y1="21.2" x2="26" y2="21.2" stroke="{MOONLIGHT_BLUE}" stroke-width="1.25" stroke-linecap="round"/>\n'
        f'  <line x1="19.5" y1="23.5" x2="26" y2="23.5" stroke="{SILVER_MARBLE}" stroke-width="1.25" stroke-linecap="round"/>\n'
        f'  <line x1="19.5" y1="25.8" x2="24.5" y2="25.8" stroke="{GONDOR_GOLD}" stroke-width="1.25" stroke-linecap="round"/>'
    ))]

    svgs["copy"] = [svg_wrap(badge_on_pointer(
        f'  <circle cx="22.5" cy="23.5" r="6.2" fill="{CANVAS_BG}" stroke="{ITHILIEN_EMERALD}" stroke-width="1.65"/>\n'
        f'  <path d="M 22.5,20.2 V 26.8 M 19.2,23.5 H 25.8" stroke="{STERLING_WHITE}" stroke-width="1.80" stroke-linecap="round"/>'
    ))]

    svgs["alias"] = [svg_wrap(badge_on_pointer(
        f'  <circle cx="22.5" cy="23.5" r="6.2" fill="{CANVAS_BG}" stroke="{GONDOR_GOLD}" stroke-width="1.60"/>\n'
        f'  <path d="M 19.8,25.8 C 20,22.8 21.8,21.4 25.0,21.4 M 23.0,19.6 L 25.4,21.4 L 23.0,23.2" '
        f'fill="none" stroke="{MOONLIGHT_BLUE}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"/>'
    ))]

    for zname, plus in [("zoom-in", True), ("zoom-out", False)]:
        vert = f'<line x1="13.5" y1="10.4" x2="13.5" y2="16.6" stroke="{MOONLIGHT_BLUE}" stroke-width="1.75" stroke-linecap="round"/>' if plus else ""
        svgs[zname] = [svg_wrap(
            f'  <line x1="19.5" y1="19.5" x2="27.2" y2="27.2" stroke="{CANVAS_BG}" stroke-width="4.4" stroke-linecap="round"/>\n'
            f'  <line x1="19.5" y1="19.5" x2="27.2" y2="27.2" stroke="{STERLING_WHITE}" stroke-width="2.1" stroke-linecap="round"/>\n'
            f'  <circle cx="13.5" cy="13.5" r="8.4" fill="{CANVAS_BG}" stroke="{STERLING_WHITE}" stroke-width="1.85"/>\n'
            f'  <circle cx="13.5" cy="13.5" r="6.5" fill="none" stroke="{STEEL_SILVER}" stroke-width="1.05"/>\n'
            f'  <line x1="10.4" y1="13.5" x2="16.6" y2="13.5" stroke="{MOONLIGHT_BLUE}" stroke-width="1.75" stroke-linecap="round"/>\n'
            f'  {vert}'
        )]

    svgs["wait"] = [svg_wrap(gondor_orbital_spinner_svg(16.0, 16.0, 10.2, i)) for i in range(8)]
    svgs["progress"] = [
        svg_wrap(badge_on_pointer(gondor_orbital_spinner_svg(22.2, 23.2, 6.0, i)))
        for i in range(8)
    ]

    return svgs


def render_svg_to_rgba(svg_text: str, size: int, tmp_dir: Path) -> Image.Image:
    svg_path = tmp_dir / "icon.svg"
    png_path = tmp_dir / f"icon_{size}.png"
    svg_path.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_path), "-o", str(png_path)],
        check=True,
    )
    with Image.open(png_path) as im:
        return im.convert("RGBA")


def write_xcursor(out_path: Path, frames: list[tuple[int, int, int, int, Image.Image]]) -> None:
    """Write standard Xcursor binary file (premultiplied ARGB little-endian)."""
    ntoc = len(frames)
    toc_entries = bytearray()
    chunks = bytearray()
    cursor_pos = 16 + ntoc * 12

    for size, hx, hy, delay, img in frames:
        w, h = img.size
        rgba = img.tobytes("raw", "RGBA")
        pixels = bytearray(w * h * 4)
        for i in range(0, len(rgba), 4):
            r, g, b, a = rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]
            pr = (r * a + 127) // 255
            pg = (g * a + 127) // 255
            pb = (b * a + 127) // 255
            pixels[i] = pb
            pixels[i + 1] = pg
            pixels[i + 2] = pr
            pixels[i + 3] = a

        toc_entries += struct.pack("<III", 0xFFFD0002, size, cursor_pos)
        chunks += struct.pack("<9I", 36, 0xFFFD0002, size, 1, w, h, hx, hy, delay)
        chunks += pixels
        cursor_pos += 36 + len(pixels)

    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    out_path.write_bytes(header + toc_entries + chunks)


def write_hlc(
    out_path: Path,
    name: str,
    svg_frames: list[str],
    hx_norm: float,
    hy_norm: float,
    overrides: list[str],
) -> None:
    """Package a native SVG Hyprcursor (.hlc) zip archive."""
    meta_lines = [
        "resize_algorithm = none",
        f"hotspot_x = {hx_norm:.4f}",
        f"hotspot_y = {hy_norm:.4f}",
    ]
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if len(svg_frames) == 1:
            fname = f"{name}.svg"
            meta_lines.append(f"define_size = 0, {fname}")
            zf.writestr(fname, svg_frames[0])
        else:
            for idx, frame in enumerate(svg_frames):
                fname = f"{name}_{idx:02d}.svg"
                meta_lines.append(f"define_size = 0, {fname}, {FRAME_DELAY_MS}")
                zf.writestr(fname, frame)
        for ov in overrides:
            meta_lines.append(f"define_override = {ov}")
        zf.writestr("meta.hl", "\n".join(meta_lines) + "\n")


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def render_cursor_preview_sheet(svg_map: dict[str, list[str]], out_path: Path, tmp_dir: Path) -> None:
    W, H = 1600, 820
    bg = (5, 6, 8)
    panel = (14, 17, 23)
    raised = (30, 38, 54)
    silver = (248, 250, 252)
    marble = (226, 232, 240)
    moon = (125, 211, 252)
    gold = (212, 175, 55)
    emerald = (16, 185, 129)
    crimson = (220, 38, 38)
    muted = (100, 116, 139)

    img = Image.new("RGBA", (W, H), (*bg, 255))
    draw = ImageDraw.Draw(img)

    draw.rectangle([14, 14, W - 14, H - 14], outline=(*marble, 190), width=1)
    draw.rectangle([20, 20, W - 20, H - 20], outline=(*raised, 245), width=2)

    f_title = ImageFont.truetype(resolve_font("Copperplate Gothic Bold"), 40)
    f_bold_path = resolve_font("JetBrainsMono Nerd Font:style=Bold")
    f_reg_path = resolve_font("JetBrainsMono Nerd Font:style=Regular")
    f_sub = ImageFont.truetype(f_reg_path, 14)
    f_badge = ImageFont.truetype(f_bold_path, 13)
    f_name = ImageFont.truetype(f_bold_path, 13)
    f_desc = ImageFont.truetype(f_reg_path, 11)
    f_sec = ImageFont.truetype(f_bold_path, 14)

    draw.text((48, 30), "ANDÚRIL", font=f_title, fill=(*silver, 255))
    draw.text((48, 84), "MIDDLE EARTH — THE WHITE CITY CURSOR PACK  //  #F8FAFC STERLING • #050608 OBSIDIAN • #7DD3FC MOONLIGHT • #D4AF37 GOLD", font=f_sub, fill=(*marble, 235))

    bx0, by0, bx1, by1 = 948, 42, 1552, 82
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=4, fill=(*panel, 255), outline=(*moon, 200), width=1)
    draw.text((bx0 + 20, by0 + 12), "XCURSOR 24/32/48px  •  HYPRCURSOR .HLC  •  94 ENTRIES", font=f_badge, fill=(*silver, 255))

    draw.rectangle([48, 110, 680, 114], fill=(*silver, 245))
    draw.rectangle([690, 110, 1180, 114], fill=(*moon, 245))
    draw.rectangle([1190, 110, 1410, 114], fill=(*gold, 245))
    draw.rectangle([1420, 110, W - 48, 114], fill=(*emerald, 245))

    grid_items = [
        ("default", "Andúril Blade"),
        ("pointer", "Gondor Gauntlet"),
        ("text", "Silver I-Beam"),
        ("crosshair", "Star Reticle"),
        ("grab", "Open Grip"),
        ("grabbing", "Locked Grip"),
        ("all-resize", "4-Way Move"),
        ("not-allowed", "Mordor Ward"),
        ("ew-resize", "Resize H"),
        ("ns-resize", "Resize V"),
        ("nwse-resize", "Resize NW-SE"),
        ("nesw-resize", "Resize NE-SW"),
        ("col-resize", "Split Col"),
        ("row-resize", "Split Row"),
        ("copy", "Ithilien Copy"),
        ("progress", "Blade + Star"),
    ]

    cols = 8
    margin_x = 48
    gap_x = 14
    card_w = (W - 2 * margin_x - (cols - 1) * gap_x) // cols
    card_h = 178
    row_ys = [134, 328]
    row_accents = [silver, moon, gold]

    for idx, (cname, cdesc) in enumerate(grid_items):
        r = idx // cols
        c = idx % cols
        x0 = margin_x + c * (card_w + gap_x)
        y0 = row_ys[r]
        x1 = x0 + card_w
        y1 = y0 + card_h

        draw.rounded_rectangle([x0, y0, x1, y1], radius=5, fill=(*panel, 255), outline=(*raised, 235), width=1)
        top_accent = crimson if cname == "not-allowed" else (emerald if cname == "copy" else row_accents[(r * 3 + c) % 3])
        draw.rectangle([x0 + 10, y0, x1 - 10, y0 + 2], fill=(*top_accent, 230))

        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 12, x1 - 12, y0 + 122
        draw.rounded_rectangle([sx0, sy0, sx1, sy1], radius=4, fill=(*bg, 255), outline=(*raised, 210), width=1)

        icon = render_svg_to_rgba(svg_map[cname][0], 84, tmp_dir)
        img.alpha_composite(icon, ((sx0 + sx1) // 2 - 42, (sy0 + sy1) // 2 - 42))

        tw1 = draw.textlength(cname, font=f_name)
        tw2 = draw.textlength(cdesc, font=f_desc)
        draw.text(((x0 + x1) / 2 - tw1 / 2, y0 + 132), cname, font=f_name, fill=(*silver, 255))
        draw.text(((x0 + x1) / 2 - tw2 / 2, y0 + 153), cdesc, font=f_desc, fill=(*muted, 255))

    draw.text(
        (48, 530),
        "WAIT SPINNER  //  8-FRAME WHITE CITY & SEVEN STARS ORBITAL (#F8FAFC STERLING • #7DD3FC MOONLIGHT • #D4AF37 GOLD  |  85ms)",
        font=f_sec,
        fill=(*moon, 250),
    )

    box_x0, box_y0, box_x1, box_y1 = 48, 560, W - 48, 758
    draw.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=6, fill=(*panel, 255), outline=(*raised, 235), width=1)

    f_pad_x = 18
    f_gap = 14
    fw = (box_x1 - box_x0 - 2 * f_pad_x - 7 * f_gap) // 8
    cycle_cols = [silver, moon, gold]
    for i in range(8):
        fx0 = box_x0 + f_pad_x + i * (fw + f_gap)
        fy0 = box_y0 + 16
        fx1 = fx0 + fw
        fy1 = fy0 + 116
        draw.rounded_rectangle([fx0, fy0, fx1, fy1], radius=4, fill=(*bg, 255), outline=(*raised, 220), width=1)

        frame_img = render_svg_to_rgba(svg_map["wait"][i], 84, tmp_dir)
        img.alpha_composite(frame_img, ((fx0 + fx1) // 2 - 42, (fy0 + fy1) // 2 - 42))

        lbl = f"FRAME {i + 1:02d}"
        deg = f"{i * 45}°"
        draw.text(((fx0 + fx1) / 2 - draw.textlength(lbl, font=f_name) / 2, fy1 + 12), lbl, font=f_name, fill=(*silver, 255))
        draw.text(((fx0 + fx1) / 2 - draw.textlength(deg, font=f_desc) / 2, fy1 + 33), deg, font=f_desc, fill=(*cycle_cols[i % 3], 255))

    draw.text(
        (48, 776),
        "PALETTE: CARBON OLED #050608  •  STERLING #F8FAFC  •  MOONLIGHT #7DD3FC  •  GOLD #D4AF37  •  EMERALD #10B981",
        font=f_desc,
        fill=(*marble, 220),
    )
    colophon = "MIDDLE EARTH — THE WHITE CITY // BUILT BY TECHAERIS"
    draw.text((W - 48 - draw.textlength(colophon, font=f_desc), 776), colophon, font=f_desc, fill=(*moon, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, format="WEBP", quality=88, method=6)


def enforce_permissions(base_dir: Path) -> None:
    os.chmod(base_dir, 0o755)
    for root, dirs, files in os.walk(base_dir):
        os.chmod(root, 0o755)
        for d in dirs:
            os.chmod(Path(root) / d, 0o755)
        for f in files:
            p = Path(root) / f
            if not p.is_symlink():
                os.chmod(p, 0o644)


def verify_cursor_pack(base_dir: Path) -> None:
    for mf in ("index.theme", "manifest.hl"):
        p = base_dir / mf
        assert p.is_file() and p.stat().st_size > 20, f"Invalid or empty manifest: {p}"

    xcur_dir = base_dir / "cursors"
    hcur_dir = base_dir / "hyprcursors"

    essential = [
        "default", "left_ptr", "pointer", "text", "wait", "progress",
        "arrow", "crosshair", "help", "move", "not-allowed", "grab",
        "grabbing", "hand1", "hand2", "col-resize", "row-resize",
    ]
    for name in essential:
        p = xcur_dir / name
        assert p.exists(), f"Missing essential XCursor entry: {p}"
        resolved = p.resolve()
        assert resolved.is_file() and resolved.stat().st_size > 64, f"Empty/broken cursor target: {p} -> {resolved}"
        assert resolved.read_bytes()[:4] == b"Xcur", f"Invalid XCursor header: {resolved}"

    for entry in xcur_dir.iterdir():
        resolved = entry.resolve()
        assert resolved.is_file() and resolved.stat().st_size > 64, f"Broken XCursor entry: {entry}"
        assert resolved.read_bytes()[:4] == b"Xcur", f"Invalid XCursor magic: {entry}"

    for hlc in hcur_dir.glob("*.hlc"):
        assert hlc.stat().st_size > 64, f"Empty .hlc archive: {hlc}"
        with zipfile.ZipFile(hlc, "r") as zf:
            names = zf.namelist()
            assert "meta.hl" in names, f"Missing meta.hl in {hlc}"
            svgs = [n for n in names if n.endswith(".svg")]
            assert len(svgs) >= 1, f"Missing SVG payload in {hlc}"
            for s in svgs:
                assert len(zf.read(s)) > 50, f"Empty SVG {s} in {hlc}"


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    base_dir = script_dir / THEME_NAME
    xcur_dir = base_dir / "cursors"
    hcur_dir = base_dir / "hyprcursors"
    xcur_dir.mkdir(parents=True, exist_ok=True)
    hcur_dir.mkdir(parents=True, exist_ok=True)

    (base_dir / "index.theme").write_text(
        f"[Icon Theme]\nName={THEME_NAME}\nComment={THEME_COMMENT}\nInherits=Adwaita\n",
        encoding="utf-8",
    )
    (base_dir / "manifest.hl").write_text(
        f"name = {THEME_NAME}\n"
        f"description = {THEME_COMMENT}\n"
        "version = 1.0\n"
        "cursors_directory = hyprcursors\n",
        encoding="utf-8",
    )

    svg_map = build_svg_map()
    alias_count = 0

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name, frames in svg_map.items():
            hx32, hy32 = HOTSPOTS[name]
            hx_norm = hx32 / 32.0
            hy_norm = hy32 / 32.0
            overrides = OVERRIDES.get(name, [])

            xcursor_frames: list[tuple[int, int, int, int, Image.Image]] = []
            for size in SIZES:
                hx = int(round(hx_norm * size))
                hy = int(round(hy_norm * size))
                delay = FRAME_DELAY_MS if len(frames) > 1 else 50
                for frame_svg in frames:
                    img = render_svg_to_rgba(frame_svg, size, tmp_path)
                    xcursor_frames.append((size, hx, hy, delay, img))
            write_xcursor(xcur_dir / name, xcursor_frames)

            for alias in overrides:
                link_path = xcur_dir / alias
                if link_path.exists() or link_path.is_symlink():
                    link_path.unlink()
                os.symlink(name, link_path)
                alias_count += 1

            write_hlc(hcur_dir / f"{name}.hlc", name, frames, hx_norm, hy_norm, overrides)

        preview_out = script_dir.parent / "assets" / "cursor-preview.webp"
        render_cursor_preview_sheet(svg_map, preview_out, tmp_path)
        print(f"Rendered cursor preview sheet -> {preview_out} ({preview_out.stat().st_size // 1024} KiB)")

    enforce_permissions(base_dir)
    verify_cursor_pack(base_dir)
    print(f"Verified {len(svg_map)} XCursor binaries (24/32/48px, {alias_count} symlinks) + {len(svg_map)} SVG Hyprcursors in {base_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
