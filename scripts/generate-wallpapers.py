#!/usr/bin/env python3
"""Generate 33 native 2880x1800 (16:10) Moonlit Marble on CarbonOLED stained-glass
WebP wallpapers for "Middle Earth - The White City" (`middle-earth-the-white-city`).

- Plates 01–27 (Solo Gondor Lancet Windows — Alternating Split Layout):
  * Carved white-marble & sterling-silver filigree lancet arches (#CBD5E1 / #94A3B8)
    with a stylized White Tree & Seven Stars tympanum medallion, set against pure
    CarbonOLED black (#050608) with a soft, cool moonlight-silver rim glow behind
    the arch (no faint ghosted side windows).
  * Alternating left/right split: odd plates = window LEFT, editorial text RIGHT;
    even plates = window RIGHT, editorial text LEFT.
  * Preserves 100% of every source image's natural aspect ratio (1:2 for @ItsDone2000's
    untouched 1024x2048 plates; 9:16 for Techaeris's refined 1134x2016 plates) with
    ZERO stretching or cropping of key details.
  * Wide-tracked serif/Gondor editorial nameplate in crisp silver-white (#F8FAFC):
    Eyebrow (`MIDDLE EARTH — THE WHITE CITY`), sterling-silver divider with star/diamond
    flourish, large title, and concise scene subtitle.
  * Proper artist attribution in the discreet bottom-corner footer:
    `ART BY @ITSDONE2000 • BUILT BY TECHAERIS` (for `itsdone2000_` plates) or
    `BUILT BY TECHAERIS` (for Techaeris plates).
- Plates 28–33 (Bonus Minas Tirith Colonnade Triptychs & Diptych):
  * 2 or 3 complementary windows side-by-side in carved white-marble & silver arches
    with >=64px top Waybar clearance so nothing clips behind the bar.

Run with:
  uv run --with pillow --with numpy python3 scripts/generate-wallpapers.py \
    --output-dir backgrounds --preview-dir assets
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
MINAS_SHADOW = (14, 17, 23)    # #0E1117
SILVER_WHITE = (248, 250, 252) # #F8FAFC
STERLING = (226, 232, 240)     # #E2E8F0
MARBLE_LIGHT = (203, 213, 225) # #CBD5E1
STEEL_SILVER = (148, 163, 184) # #94A3B8
MOONLIGHT = (125, 211, 252)    # #7DD3FC
GONDOR_GOLD = (212, 175, 55)   # #D4AF37
MUTED_STONE = (100, 116, 139)  # #64748B


@dataclass(frozen=True)
class ArtSpec:
    key: str
    filename: str
    plate_slug: str
    nameplate: str
    subtitle: str
    artist: str  # "itsdone2000" or "techaeris"
    rim_tint: tuple[int, int, int] = MOONLIGHT
    glow_strength: float = 0.44


ARTS: dict[str, ArtSpec] = {
    "aragorn": ArtSpec(
        key="aragorn",
        filename="2ed23087-d8b1-41af-97ec-a5530b088af1.jpg",
        plate_slug="01-aragorn-anduril-white-tree",
        nameplate="ARAGORN",
        subtitle="HEIR OF ISILDUR  •  ANDÚRIL BEFORE THE WHITE TREE",
        artist="techaeris",
        rim_tint=(125, 211, 252),
    ),
    "balrog": ArtSpec(
        key="balrog",
        filename="itsdone2000_4.jpg",
        plate_slug="02-gandalf-and-the-balrog",
        nameplate="GANDALF & THE BALROG",
        subtitle="THE BRIDGE OF KHAZAD-DÛM",
        artist="itsdone2000",
        rim_tint=(186, 206, 228),
    ),
    "galadriel": ArtSpec(
        key="galadriel",
        filename="78213f99-c840-4e2e-b8e2-6a9df68e76a6.jpg",
        plate_slug="03-galadriel-light-of-earendil",
        nameplate="GALADRIEL",
        subtitle="LADY OF LOTHLÓRIEN  •  LIGHT OF EÄRENDIL",
        artist="techaeris",
        rim_tint=(186, 230, 253),
    ),
    "frodo": ArtSpec(
        key="frodo",
        filename="itsdone2000_3.jpg",
        plate_slug="04-frodo-baggins-ring-bearer",
        nameplate="FRODO BAGGINS",
        subtitle="THE RING-BEARER  •  BETWEEN SHIRE AND MORDOR",
        artist="itsdone2000",
        rim_tint=(203, 213, 225),
    ),
    "sauron": ArtSpec(
        key="sauron",
        filename="0eac16a9-d77d-4dc6-a4e8-cc070d6adc74.jpg",
        plate_slug="05-sauron-the-dark-lord",
        nameplate="SAURON",
        subtitle="THE DARK LORD  •  BARAD-DÛR & THE ONE RING",
        artist="techaeris",
        rim_tint=(190, 200, 216),
    ),
    "legolas": ArtSpec(
        key="legolas",
        filename="itsdone2000_5.jpg",
        plate_slug="06-legolas-greenleaf",
        nameplate="LEGOLAS GREENLEAF",
        subtitle="PRINCE OF MIRKWOOD  •  BOW OF THE GALADHRIM",
        artist="itsdone2000",
        rim_tint=(167, 215, 224),
    ),
    "arwen": ArtSpec(
        key="arwen",
        filename="1f1fc43d-ab13-4f28-9fd3-fdd0ce03e621.jpg",
        plate_slug="07-arwen-undomiel-evenstar",
        nameplate="ARWEN UNDÓMIEL",
        subtitle="THE EVENSTAR  •  WATERFALLS OF RIVENDELL",
        artist="techaeris",
        rim_tint=(125, 211, 252),
    ),
    "bag_end": ArtSpec(
        key="bag_end",
        filename="itsdone2000_2.jpg",
        plate_slug="08-bag-end-the-shire",
        nameplate="BAG END",
        subtitle="THE SHIRE  •  HOME OF THE BAGGINSES",
        artist="itsdone2000",
        rim_tint=(186, 220, 215),
    ),
    "boromir": ArtSpec(
        key="boromir",
        filename="b48e3a4b-9c19-4b7e-ba65-7a600aa77365.jpg",
        plate_slug="09-boromir-horn-of-gondor",
        nameplate="BOROMIR",
        subtitle="SON OF GONDOR  •  HORN OF THE WHITE TOWER",
        artist="techaeris",
        rim_tint=(203, 213, 225),
    ),
    "nazgul": ArtSpec(
        key="nazgul",
        filename="itsdone2000_6.jpg",
        plate_slug="10-the-nazgul-black-rider",
        nameplate="THE NAZGÛL",
        subtitle="BLACK RIDER  •  HUNT FOR THE ONE RING",
        artist="itsdone2000",
        rim_tint=(148, 186, 232),
    ),
    "gimli": ArtSpec(
        key="gimli",
        filename="99196965-018a-4ba7-ac3a-72c5db18e98b.jpg",
        plate_slug="11-gimli-son-of-gloin",
        nameplate="GIMLI",
        subtitle="SON OF GLÓIN  •  HALLS OF KHAZAD-DÛM",
        artist="techaeris",
        rim_tint=(203, 213, 225),
    ),
    "gollum": ArtSpec(
        key="gollum",
        filename="itsdone2000_1.jpg",
        plate_slug="12-gollum-the-precious",
        nameplate="GOLLUM",
        subtitle="THE PRECIOUS  •  BENEATH THE MISTY MOUNTAINS",
        artist="itsdone2000",
        rim_tint=(125, 211, 252),
    ),
    "elrond": ArtSpec(
        key="elrond",
        filename="1cea3527-7dc3-4e0f-a0d7-2feddf25d78a.jpg",
        plate_slug="13-elrond-lord-of-rivendell",
        nameplate="ELROND",
        subtitle="LORD OF RIVENDELL  •  LAST ALLIANCE OF ELVES & MEN",
        artist="techaeris",
        rim_tint=(125, 211, 252),
    ),
    "faramir": ArtSpec(
        key="faramir",
        filename="623f945d-a099-4516-a7a3-6a3f2a2dd875.jpg",
        plate_slug="14-faramir-captain-of-ithilien",
        nameplate="FARAMIR",
        subtitle="CAPTAIN OF ITHILIEN  •  RANGER OF GONDOR",
        artist="techaeris",
        rim_tint=(148, 200, 236),
    ),
    "samwise": ArtSpec(
        key="samwise",
        filename="6260ed4a-262a-43ca-8100-97eb5d3d0826.jpg",
        plate_slug="15-samwise-gamgee-the-brave",
        nameplate="SAMWISE GAMGEE",
        subtitle="THE BRAVE  •  PHIAL OF GALADRIEL & LANTERN",
        artist="techaeris",
        rim_tint=(186, 226, 248),
    ),
    "witch_king": ArtSpec(
        key="witch_king",
        filename="7b7a3688-69fe-459e-8d31-06c46ce00c70.jpg",
        plate_slug="16-witch-king-of-angmar",
        nameplate="WITCH-KING OF ANGMAR",
        subtitle="LORD OF THE NAZGÛL  •  MINAS MORGUL",
        artist="techaeris",
        rim_tint=(164, 184, 226),
    ),
    "theoden": ArtSpec(
        key="theoden",
        filename="f707a3e1-dac4-4c49-a7a5-907485bcbe28.jpg",
        plate_slug="17-king-theoden-rohirrim",
        nameplate="KING THÉODEN",
        subtitle="LORD OF THE MARK  •  CHARGE OF THE ROHIRRIM",
        artist="techaeris",
        rim_tint=(214, 220, 232),
    ),
    "eowyn": ArtSpec(
        key="eowyn",
        filename="a178802f-ec80-4e2f-9e07-09cbb2be132a.jpg",
        plate_slug="18-eowyn-shieldmaiden-of-rohan",
        nameplate="ÉOWYN",
        subtitle="SHIELDMAIDEN OF ROHAN  •  WHITE HORSE BANNER",
        artist="techaeris",
        rim_tint=(186, 220, 242),
    ),
    "saruman": ArtSpec(
        key="saruman",
        filename="9da08a08-e55b-4695-93a0-f649465b62ad.jpg",
        plate_slug="19-saruman-the-white",
        nameplate="SARUMAN THE WHITE",
        subtitle="TOWER OF ORTHANC  •  THE PALANTÍR",
        artist="techaeris",
        rim_tint=(203, 213, 225),
    ),
    "treebeard": ArtSpec(
        key="treebeard",
        filename="1e3c76be-06bb-4c22-b0b3-6efcddb3080f.jpg",
        plate_slug="20-treebeard-merry-and-pippin",
        nameplate="TREEBEARD",
        subtitle="SHEPHERD OF FANGORN  •  MERRY & PIPPIN",
        artist="techaeris",
        rim_tint=(176, 218, 214),
    ),
    "isildur": ArtSpec(
        key="isildur",
        filename="864b6dcb-efc8-4367-8f2d-2df838037747.jpg",
        plate_slug="21-isildur-shattering-of-narsil",
        nameplate="ISILDUR",
        subtitle="THE LAST ALLIANCE  •  SHATTERING OF NARSIL",
        artist="techaeris",
        rim_tint=(203, 213, 225),
    ),
    "frodo_doom": ArtSpec(
        key="frodo_doom",
        filename="AHlF8ZdTu_3zRF6S3S-k4km11sIAmGl-0AAAXUFKil2mYflI4tji1oe62dh5uFt4jmtGW14RX8kZjmcyYyL658kaNmWvNJBAsGglbMURPZ36tUTIYwZWchyVZiGiIpj9ci9fdjFFhOWaVIAULblEMZFWPhgZEfLEI7mMRbNWp4voFq5ZbwR7EQ=s1344-rw.jpg",
        plate_slug="22-frodo-at-mount-doom",
        nameplate="FRODO AT MOUNT DOOM",
        subtitle="THE CRACKS OF DOOM  •  END OF THE QUEST",
        artist="techaeris",
        rim_tint=(203, 213, 225),
    ),
    "bilbo": ArtSpec(
        key="bilbo",
        filename="cb0a4d65-3d1e-407f-bdc2-f0f2a2bfa29d.jpg",
        plate_slug="23-bilbo-baggins-red-book",
        nameplate="BILBO BAGGINS",
        subtitle="THERE AND BACK AGAIN  •  THE RED BOOK OF WESTMARCH",
        artist="techaeris",
        rim_tint=(203, 213, 225),
    ),
    "king_dead": ArtSpec(
        key="king_dead",
        filename="ad0d6af6-f9de-4ba3-b677-e775b0d40c0a.jpg",
        plate_slug="24-king-of-the-dead-oathbreakers",
        nameplate="KING OF THE DEAD",
        subtitle="PATHS OF THE DEAD  •  HOST OF DUNHARROW",
        artist="techaeris",
        rim_tint=(134, 224, 224),
    ),
    "shelob": ArtSpec(
        key="shelob",
        filename="a53e4b53-b7b0-464d-8767-8cd79d97267d.jpg",
        plate_slug="25-shelob-cirith-ungol",
        nameplate="SHELOB",
        subtitle="CIRITH UNGOL  •  THE LIGHT IN THE DARK",
        artist="techaeris",
        rim_tint=(148, 198, 232),
    ),
    "lurtz": ArtSpec(
        key="lurtz",
        filename="a5ef666c-b771-4b90-a9e0-4aa7f7117406.jpg",
        plate_slug="26-lurtz-white-hand",
        nameplate="LURTZ",
        subtitle="URUK-HAI CAPTAIN  •  THE WHITE HAND OF SARUMAN",
        artist="techaeris",
        rim_tint=(184, 198, 216),
    ),
    "gothmog": ArtSpec(
        key="gothmog",
        filename="aa7559c0-7d94-42ec-b88d-5d2b592f6b3a.jpg",
        plate_slug="27-gothmog-siege-of-minas-tirith",
        nameplate="GOTHMOG",
        subtitle="LIEUTENANT OF MORGUL  •  SIEGE OF MINAS TIRITH",
        artist="techaeris",
        rim_tint=(190, 200, 216),
    ),
}

SOLO_PLATES: list[tuple[int, str]] = [
    (1, "aragorn"),
    (2, "balrog"),
    (3, "galadriel"),
    (4, "frodo"),
    (5, "sauron"),
    (6, "legolas"),
    (7, "arwen"),
    (8, "bag_end"),
    (9, "boromir"),
    (10, "nazgul"),
    (11, "gimli"),
    (12, "gollum"),
    (13, "elrond"),
    (14, "faramir"),
    (15, "samwise"),
    (16, "witch_king"),
    (17, "theoden"),
    (18, "eowyn"),
    (19, "saruman"),
    (20, "treebeard"),
    (21, "isildur"),
    (22, "frodo_doom"),
    (23, "bilbo"),
    (24, "king_dead"),
    (25, "shelob"),
    (26, "lurtz"),
    (27, "gothmog"),
]

ROMAN = {
    1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX",
    10: "X", 11: "XI", 12: "XII", 13: "XIII", 14: "XIV", 15: "XV", 16: "XVI", 17: "XVII",
    18: "XVIII", 19: "XIX", 20: "XX", 21: "XXI", 22: "XXII", 23: "XXIII", 24: "XXIV",
    25: "XXV", 26: "XXVI", 27: "XXVII",
}

COLLAGES = [
    {
        "num": 28,
        "slug": "28-the-three-hunters",
        "title": "THE THREE HUNTERS",
        "subtitle": "PRINCE OF MIRKWOOD  •  HEIR OF ISILDUR  •  LORD OF THE GLITTERING CAVES",
        "keys": ["legolas", "aragorn", "gimli"],
    },
    {
        "num": 29,
        "slug": "29-dark-lords-and-shadow",
        "title": "DARK LORDS & SHADOW",
        "subtitle": "LORD OF THE NAZGÛL  •  THE DARK LORD  •  FLAME OF UDÛN",
        "keys": ["witch_king", "sauron", "balrog"],
    },
    {
        "num": 30,
        "slug": "30-light-of-the-elves",
        "title": "LIGHT OF THE ELVES",
        "subtitle": "LORD OF RIVENDELL  •  LADY OF LOTHLÓRIEN  •  THE EVENSTAR",
        "keys": ["elrond", "galadriel", "arwen"],
    },
    {
        "num": 31,
        "slug": "31-the-ring-bearers",
        "title": "THE RING-BEARERS",
        "subtitle": "THERE AND BACK AGAIN  •  THE RING-BEARER  •  THE PRECIOUS",
        "keys": ["bilbo", "frodo", "gollum"],
    },
    {
        "num": 32,
        "slug": "32-riders-and-kings",
        "title": "RIDERS & KINGS",
        "subtitle": "SON OF GONDOR  •  LORD OF THE MARK  •  SHIELDMAIDEN OF ROHAN",
        "keys": ["boromir", "theoden", "eowyn"],
    },
    {
        "num": 33,
        "slug": "33-fellowship-of-the-shire",
        "title": "FELLOWSHIP OF THE SHIRE",
        "subtitle": "BAG END OF HOBBITON  •  THE LIGHT IN DARK PLACES",
        "keys": ["bag_end", "samwise"],
    },
]


def rgb_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def mix_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(round(a[0] * (1.0 - t) + b[0] * t)),
        int(round(a[1] * (1.0 - t) + b[1] * t)),
        int(round(a[2] * (1.0 - t) + b[2] * t)),
    )


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def load_artwork_path(spec: ArtSpec, orig_dir: Path, refined_dir: Path) -> Path:
    fullbleed_dir = refined_dir.parent / "fullbleed"
    fb_path = fullbleed_dir / f"{Path(spec.filename).stem}.png"
    if fb_path.is_file():
        return fb_path
    if spec.artist == "itsdone2000":
        return orig_dir / spec.filename
    refined_path = refined_dir / f"{Path(spec.filename).stem}.png"
    if refined_path.is_file():
        return refined_path
    return orig_dir / spec.filename


def build_moonlit_carbon_canvas(
    window_centers: list[tuple[float, float, float, float, ArtSpec]],
    is_solo: bool = False,
) -> Image.Image:
    """Create a pure CarbonOLED black (#050608) canvas with a soft, cool
    moonlight-silver rim glow localized behind each carved Gondor arch.
    No faint ghosted side windows; open half remains pure #050608."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    canvas = np.zeros((H, W, 3), dtype=np.float32)
    canvas[:, :, 0] = CARBON_OLED[0]
    canvas[:, :, 1] = CARBON_OLED[1]
    canvas[:, :, 2] = CARBON_OLED[2]

    # Very subtle carved marble dust texture strictly within the moonlight halo
    rng = np.random.default_rng(3019)
    noise_small = rng.normal(0.0, 1.0, (H // 4, W // 4)).astype(np.float32)
    noise_img = Image.fromarray(np.clip((noise_small * 24 + 128), 0, 255).astype(np.uint8), mode="L")
    noise_img = noise_img.resize((W, H), Image.Resampling.BILINEAR)
    marble_tex = (np.asarray(noise_img, dtype=np.float32) - 128.0) / 128.0

    total_illum = np.zeros((H, W), dtype=np.float32)

    for cx, cy, win_w, win_h, spec in window_centers:
        rx = win_w * (0.78 if is_solo else 0.84)
        ry = win_h * 0.58
        dx = (xx - cx) / rx
        dy = (yy - cy) / ry
        dist2 = dx * dx + dy * dy

        # Crisp moonlight-silver rim glow tight behind the lancet + soft cool breath
        tight = np.exp(-dist2 * 2.35)
        broad = np.exp(-dist2 * 0.82)

        edge_y = np.clip(1.0 - np.maximum(0.0, np.abs(yy - H / 2.0) / (H * 0.495) - 0.76) / 0.24, 0.0, 1.0)
        if is_solo:
            falloff = (edge_y ** 1.25) * np.exp(-np.maximum(0.0, np.abs(dx) - 0.72) ** 2 * 1.35)
        else:
            edge_x = np.clip(1.0 - np.maximum(0.0, np.abs(xx - W / 2.0) / (W * 0.495) - 0.72) / 0.28, 0.0, 1.0)
            falloff = (edge_x * edge_y) ** 1.25

        # Cool moonlight-silver (#CBD5E1 -> #7DD3FC) with a faint nod to each window's tint
        silver_col = np.array(MARBLE_LIGHT, dtype=np.float32)
        moon_col = np.array(mix_rgb(MOONLIGHT, spec.rim_tint, 0.45), dtype=np.float32)
        v_blend = np.clip((yy - (cy - win_h * 0.5)) / max(1.0, win_h), 0.0, 1.0)

        glow = (tight * 0.28 + broad * 0.11) * spec.glow_strength * falloff
        total_illum += glow

        for ch in range(3):
            col_ch = silver_col[ch] * (0.62 - 0.18 * v_blend) + moon_col[ch] * (0.38 + 0.18 * v_blend)
            canvas[:, :, ch] += glow * col_ch

    # Very subtle cool marble sheen strictly inside the illuminated halo
    stone_lift = np.array([5.5, 6.5, 8.5], dtype=np.float32)
    stone_mod = np.clip(1.0 + marble_tex * 0.16, 0.65, 1.25)
    illum_clamped = np.clip(total_illum * 1.35, 0.0, 1.0)
    for ch in range(3):
        canvas[:, :, ch] += illum_clamped * stone_lift[ch] * stone_mod

    arr = np.clip(canvas, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


def gondor_lancet_svg(windows: list[dict], is_colonnade: bool = False) -> str:
    """Build crisp vector SVG overlay for Minas Tirith carved white-marble &
    sterling-silver filigree lancet arches (#CBD5E1 / #94A3B8), stylized White
    Tree & Seven Stars tympanum tracery, sculpted sills, and subtle colonnade
    spandrel moldings."""
    defs: list[str] = []
    layers: list[str] = []

    # Shared Gondor white-marble & sterling-silver gradients
    defs.append(
        '    <linearGradient id="marbleOuter" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#e2e8f0" stop-opacity="0.92"/>\n'
        '      <stop offset="32%" stop-color="#cbd5e1" stop-opacity="0.86"/>\n'
        '      <stop offset="68%" stop-color="#94a3b8" stop-opacity="0.78"/>\n'
        '      <stop offset="100%" stop-color="#475569" stop-opacity="0.84"/>\n'
        '    </linearGradient>\n'
        '    <linearGradient id="marbleInner" x1="100%" y1="0%" x2="0%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#94a3b8" stop-opacity="0.82"/>\n'
        '      <stop offset="50%" stop-color="#cbd5e1" stop-opacity="0.88"/>\n'
        '      <stop offset="100%" stop-color="#64748b" stop-opacity="0.76"/>\n'
        '    </linearGradient>\n'
        '    <linearGradient id="silverFiligree" x1="0%" y1="0%" x2="0%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#f8fafc" stop-opacity="0.96"/>\n'
        '      <stop offset="55%" stop-color="#cbd5e1" stop-opacity="0.86"/>\n'
        '      <stop offset="100%" stop-color="#7dd3fc" stop-opacity="0.74"/>\n'
        '    </linearGradient>\n'
        '    <linearGradient id="sillMarble" x1="0%" y1="0%" x2="0%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#cbd5e1"/>\n'
        '      <stop offset="30%" stop-color="#64748b"/>\n'
        '      <stop offset="100%" stop-color="#1e293b"/>\n'
        '    </linearGradient>'
    )

    # Optional subtle Minas Tirith colonnade connecting cornice bar for diptychs/triptychs
    if is_colonnade and len(windows) >= 2:
        left_w = windows[0]
        right_w = windows[-1]
        col_x0 = left_w["x"] - 54.0
        col_x1 = right_w["x"] + right_w["art_w"] + 54.0
        sill_y = max(w["y_art"] + w["art_h"] for w in windows) + 18.0
        layers.append(
            f'  <g id="colonnade_base">\n'
            f'    <line x1="{col_x0:.1f}" y1="{sill_y + 12:.1f}" x2="{col_x1:.1f}" y2="{sill_y + 12:.1f}" stroke="#94a3b8" stroke-opacity="0.34" stroke-width="1.5"/>\n'
            f'    <line x1="{col_x0 + 24:.1f}" y1="{sill_y + 18:.1f}" x2="{col_x1 - 24:.1f}" y2="{sill_y + 18:.1f}" stroke="#cbd5e1" stroke-opacity="0.18" stroke-width="1.0"/>\n'
            f'  </g>'
        )

    for idx, win in enumerate(windows):
        x0 = win["x"]
        y_art = win["y_art"]
        aw = win["art_w"]
        ah = win["art_h"]
        arch_h = win["arch_h"]

        x1 = x0 + aw
        cx = x0 + aw / 2.0
        y_bot = y_art + ah
        y_apex = y_art - arch_h

        defs.append(
            f'    <radialGradient id="tympMoon{idx}" cx="50%" cy="60%" r="62%">\n'
            f'      <stop offset="0%" stop-color="#7dd3fc" stop-opacity="0.30"/>\n'
            f'      <stop offset="45%" stop-color="#334155" stop-opacity="0.52"/>\n'
            f'      <stop offset="100%" stop-color="#050608" stop-opacity="0.96"/>\n'
            f'    </radialGradient>'
        )

        def arch_path(m: float, bot_ext: float = 0.0) -> str:
            lx = x0 - m
            rx = x1 + m
            ty = y_apex - m * 1.24
            sy = y_art + 2.0
            by = y_bot + m * 0.48 + bot_ext
            ctrl_y = ty + (sy - ty) * 0.34
            return (
                f"M {lx:.1f},{by:.1f} L {lx:.1f},{sy:.1f} "
                f"Q {lx:.1f},{ctrl_y:.1f} {cx:.1f},{ty:.1f} "
                f"Q {rx:.1f},{ctrl_y:.1f} {rx:.1f},{sy:.1f} "
                f"L {rx:.1f},{by:.1f} Z"
            )

        tymp_ctrl_y = y_apex + arch_h * 0.34
        tymp_d = (
            f"M {x0:.1f},{y_art:.1f} "
            f"Q {x0:.1f},{tymp_ctrl_y:.1f} {cx:.1f},{y_apex:.1f} "
            f"Q {x1:.1f},{tymp_ctrl_y:.1f} {x1:.1f},{y_art:.1f} Z"
        )
        defs.append(f'    <clipPath id="tympClip{idx}"><path d="{tymp_d}"/></clipPath>')

        outer_marble = arch_path(32.0, bot_ext=8.0)
        mid_recess = arch_path(22.0, bot_ext=4.0)
        silver_bead = arch_path(14.0, bot_ext=0.0)
        inner_lead = arch_path(4.5, bot_ext=0.0)

        # White Tree of Gondor & Seven Stars filigree inside tympanum
        med_cy = y_art - arch_h * 0.42
        med_r = min(aw * 0.135, arch_h * 0.33)
        side_cx_l = cx - aw * 0.25
        side_cx_r = cx + aw * 0.25
        side_cy = y_art - arch_h * 0.22
        side_r = med_r * 0.52

        # Stylized Gondor silver filigree tree branches inside central oculus
        tr_bot = med_cy + med_r * 0.68
        tr_top = med_cy - med_r * 0.42
        tree_svg = (
            f'<line x1="{cx:.1f}" y1="{tr_bot:.1f}" x2="{cx:.1f}" y2="{tr_top:.1f}" stroke="#f8fafc" stroke-width="2.1" stroke-linecap="round"/>'
            f'<path d="M {cx:.1f},{med_cy + med_r * 0.25:.1f} Q {cx - med_r * 0.36:.1f},{med_cy + med_r * 0.08:.1f} {cx - med_r * 0.52:.1f},{med_cy - med_r * 0.22:.1f}" fill="none" stroke="#e2e8f0" stroke-width="1.5" stroke-linecap="round"/>'
            f'<path d="M {cx:.1f},{med_cy + med_r * 0.25:.1f} Q {cx + med_r * 0.36:.1f},{med_cy + med_r * 0.08:.1f} {cx + med_r * 0.52:.1f},{med_cy - med_r * 0.22:.1f}" fill="none" stroke="#e2e8f0" stroke-width="1.5" stroke-linecap="round"/>'
            f'<path d="M {cx:.1f},{med_cy - med_r * 0.02:.1f} Q {cx - med_r * 0.24:.1f},{med_cy - med_r * 0.22:.1f} {cx - med_r * 0.32:.1f},{med_cy - med_r * 0.46:.1f}" fill="none" stroke="#f8fafc" stroke-width="1.3" stroke-linecap="round"/>'
            f'<path d="M {cx:.1f},{med_cy - med_r * 0.02:.1f} Q {cx + med_r * 0.24:.1f},{med_cy - med_r * 0.22:.1f} {cx + med_r * 0.32:.1f},{med_cy - med_r * 0.46:.1f}" fill="none" stroke="#f8fafc" stroke-width="1.3" stroke-linecap="round"/>'
            f'<path d="M {cx - med_r * 0.26:.1f},{tr_bot:.1f} Q {cx:.1f},{tr_bot - 4:.1f} {cx + med_r * 0.26:.1f},{tr_bot:.1f}" fill="none" stroke="#cbd5e1" stroke-width="1.4" stroke-linecap="round"/>'
        )

        # Seven Stars of Gondor arcing above the White Tree inside the tympanum
        stars_svg = []
        for s_i in range(7):
            ang = math.radians(-150 + s_i * 20)
            sr = med_r * 0.78
            sx = cx + math.cos(ang) * sr
            sy = med_cy + math.sin(ang) * sr * 0.85
            r_s = 2.6 if s_i == 3 else 1.9
            stars_svg.append(
                f'<polygon points="{sx:.1f},{sy - r_s * 1.4:.1f} {sx + r_s * 0.55:.1f},{sy - r_s * 0.55:.1f} '
                f'{sx + r_s * 1.4:.1f},{sy:.1f} {sx + r_s * 0.55:.1f},{sy + r_s * 0.55:.1f} '
                f'{sx:.1f},{sy + r_s * 1.4:.1f} {sx - r_s * 0.55:.1f},{sy + r_s * 0.55:.1f} '
                f'{sx - r_s * 1.4:.1f},{sy:.1f} {sx - r_s * 0.55:.1f},{sy - r_s * 0.55:.1f}" '
                f'fill="#f8fafc" fill-opacity="0.92"/>'
            )

        # Filigree fan rays in tympanum
        rays = []
        for deg in range(-72, 84, 18):
            rad = math.radians(deg - 90)
            rx2 = cx + math.cos(rad) * (aw * 0.62)
            ry2 = y_art + math.sin(rad) * (arch_h * 1.12)
            rays.append(
                f'<line x1="{cx:.1f}" y1="{med_cy:.1f}" x2="{rx2:.1f}" y2="{ry2:.1f}" '
                f'stroke="#94a3b8" stroke-opacity="0.28" stroke-width="1.5"/>'
            )

        # Four-point Gondor star diamond helper
        def star4(sx: float, sy: float, sz: float, fill: str, stroke: str = "#050608") -> str:
            return (
                f'<polygon points="{sx:.1f},{sy - sz:.1f} {sx + sz * 0.36:.1f},{sy - sz * 0.36:.1f} '
                f'{sx + sz:.1f},{sy:.1f} {sx + sz * 0.36:.1f},{sy + sz * 0.36:.1f} '
                f'{sx:.1f},{sy + sz:.1f} {sx - sz * 0.36:.1f},{sy + sz * 0.36:.1f} '
                f'{sx - sz:.1f},{sy:.1f} {sx - sz * 0.36:.1f},{sy - sz * 0.36:.1f}" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="0.9"/>'
            )

        sill_x0 = x0 - 40.0
        sill_w = aw + 80.0
        sill_y0 = y_bot + 5.0
        apex_y = y_apex - 39.0

        layers.append(
            f'  <g id="gondor_window_{idx}">\n'
            # Outer carved white-marble arch molding with deep obsidian shadow recess
            f'    <path d="{outer_marble}" fill="none" stroke="#030406" stroke-width="16"/>\n'
            f'    <path d="{outer_marble}" fill="none" stroke="url(#marbleOuter)" stroke-width="7.5"/>\n'
            f'    <path d="{outer_marble}" fill="none" stroke="#f8fafc" stroke-opacity="0.46" stroke-width="1.2"/>\n'
            # Mid carved marble channel
            f'    <path d="{mid_recess}" fill="none" stroke="#0b0e15" stroke-width="12"/>\n'
            f'    <path d="{mid_recess}" fill="none" stroke="url(#marbleInner)" stroke-width="4.2"/>\n'
            # Sterling-silver filigree bead molding
            f'    <path d="{silver_bead}" fill="none" stroke="#07090e" stroke-width="8.5"/>\n'
            f'    <path d="{silver_bead}" fill="none" stroke="url(#silverFiligree)" stroke-width="1.9"/>\n'
            # Pointed tympanum with moonlit frosted glass & White Tree filigree
            f'    <g clip-path="url(#tympClip{idx})">\n'
            f'      <path d="{tymp_d}" fill="#0a0e16"/>\n'
            f'      <path d="{tymp_d}" fill="url(#tympMoon{idx})"/>\n'
            f'      {"".join(rays)}\n'
            # Side filigree trefoil medallions
            f'      <circle cx="{side_cx_l:.1f}" cy="{side_cy:.1f}" r="{side_r:.1f}" fill="#0d1320" fill-opacity="0.72" stroke="#cbd5e1" stroke-opacity="0.62" stroke-width="2.0"/>\n'
            f'      {star4(side_cx_l, side_cy, side_r * 0.62, "#cbd5e1")}\n'
            f'      <circle cx="{side_cx_r:.1f}" cy="{side_cy:.1f}" r="{side_r:.1f}" fill="#0d1320" fill-opacity="0.72" stroke="#cbd5e1" stroke-opacity="0.62" stroke-width="2.0"/>\n'
            f'      {star4(side_cx_r, side_cy, side_r * 0.62, "#cbd5e1")}\n'
            # Central White Tree of Gondor oculus
            f'      <circle cx="{cx:.1f}" cy="{med_cy:.1f}" r="{med_r + 3.5:.1f}" fill="#070a10" stroke="#94a3b8" stroke-opacity="0.65" stroke-width="2.0"/>\n'
            f'      <circle cx="{cx:.1f}" cy="{med_cy:.1f}" r="{med_r:.1f}" fill="#0e1420" stroke="#e2e8f0" stroke-opacity="0.86" stroke-width="1.6"/>\n'
            f'      {tree_svg}\n'
            f'      {"".join(stars_svg)}\n'
            # Inner pointed filigree arch rib
            f'      <path d="M {x0 + 16:.1f},{y_art:.1f} Q {x0 + 16:.1f},{tymp_ctrl_y + 10:.1f} {cx:.1f},{y_apex + 18:.1f} Q {x1 - 16:.1f},{tymp_ctrl_y + 10:.1f} {x1 - 16:.1f},{y_art:.1f}" fill="none" stroke="#cbd5e1" stroke-opacity="0.45" stroke-width="1.8"/>\n'
            f'    </g>\n'
            # Transom bar separating tympanum from artwork with silver highlight
            f'    <rect x="{x0 - 8:.1f}" y="{y_art - 5:.1f}" width="{aw + 16:.1f}" height="10" fill="#0d1118" stroke="#94a3b8" stroke-opacity="0.72" stroke-width="1.2"/>\n'
            f'    <line x1="{x0 - 4:.1f}" y1="{y_art - 4:.1f}" x2="{x1 + 4:.1f}" y2="{y_art - 4:.1f}" stroke="#f8fafc" stroke-opacity="0.58" stroke-width="1.1"/>\n'
            # Inner dark lead-came & silver hairline frame around artwork
            f'    <path d="{inner_lead}" fill="none" stroke="#050608" stroke-width="7.5"/>\n'
            f'    <path d="{inner_lead}" fill="none" stroke="#94a3b8" stroke-opacity="0.62" stroke-width="1.2"/>\n'
            f'    <rect x="{x0:.1f}" y="{y_art:.1f}" width="{aw:.1f}" height="{ah:.1f}" fill="none" stroke="#050608" stroke-width="5.0"/>\n'
            f'    <rect x="{x0:.1f}" y="{y_art:.1f}" width="{aw:.1f}" height="{ah:.1f}" fill="none" stroke="#cbd5e1" stroke-opacity="0.38" stroke-width="1.1"/>\n'
            # Carved marble spring-line capitals (left & right pilasters)
            f'    <rect x="{x0 - 38:.1f}" y="{y_art - 6:.1f}" width="32" height="12" rx="1.5" fill="url(#sillMarble)" stroke="#cbd5e1" stroke-opacity="0.55" stroke-width="1.0"/>\n'
            f'    <rect x="{x1 + 6:.1f}" y="{y_art - 6:.1f}" width="32" height="12" rx="1.5" fill="url(#sillMarble)" stroke="#cbd5e1" stroke-opacity="0.55" stroke-width="1.0"/>\n'
            # Gondor Star Finial at the lancet apex
            f'    {star4(cx, apex_y, 13.5, "#e2e8f0", "#0e1117")}\n'
            f'    <circle cx="{cx:.1f}" cy="{apex_y:.1f}" r="2.8" fill="#7dd3fc"/>\n'
            # Carved white-marble Minas Tirith window sill
            f'    <rect x="{sill_x0 + 8:.1f}" y="{sill_y0:.1f}" width="{sill_w - 16:.1f}" height="9" rx="1.5" fill="url(#sillMarble)" stroke="#cbd5e1" stroke-opacity="0.58" stroke-width="1.1"/>\n'
            f'    <rect x="{sill_x0:.1f}" y="{sill_y0 + 9:.1f}" width="{sill_w:.1f}" height="12" rx="2" fill="#0e1117" stroke="#64748b" stroke-opacity="0.72" stroke-width="1.2"/>\n'
            f'    <line x1="{sill_x0 + 12:.1f}" y1="{sill_y0 + 1:.1f}" x2="{sill_x0 + sill_w - 12:.1f}" y2="{sill_y0 + 1:.1f}" stroke="#f8fafc" stroke-opacity="0.65" stroke-width="1.4"/>\n'
            f'  </g>'
        )

    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
        f'  <defs>\n' + "\n".join(defs) + "\n  </defs>\n"
        + "\n".join(layers)
        + "\n</svg>\n"
    )


def render_svg_layer(svg_text: str, tmp_dir: Path) -> Image.Image:
    svg_path = tmp_dir / "gondor_arch.svg"
    png_path = tmp_dir / "gondor_arch.png"
    svg_path.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(W), "-h", str(H), str(svg_path), "-o", str(png_path)],
        check=True,
    )
    with Image.open(png_path) as im:
        return im.convert("RGBA")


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
    """Draw a crisp 4-point Gondor star / diamond flourish in sterling silver & moonlight."""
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


def draw_solo_editorial_nameplate(
    img: Image.Image,
    cx: float,
    cy: float,
    max_width: float,
    spec: ArtSpec,
    plate_numeral: str,
    font_paths: dict[str, str],
) -> None:
    """Editorial nameplate block in wide-tracked serif/Gondor typography (#F8FAFC):
      - Eyebrow: MIDDLE EARTH — THE WHITE CITY
      - Thin sterling-silver divider rule with small star/diamond flourish
      - Large Title: Character / Subject name
      - Subtitle / Scene Description
    """
    draw = ImageDraw.Draw(img)

    f_eyebrow = ImageFont.truetype(font_paths["gondor"], 23)
    f_plate = ImageFont.truetype(font_paths["mono"], 15)

    # Auto-size large character/subject title cleanly within max_width
    title_size = 76
    title_tracking = 7.5
    f_title = ImageFont.truetype(font_paths["gondor"], title_size)
    while title_size > 44 and tracked_text_width(draw, spec.nameplate, f_title, title_tracking) > max_width:
        title_size -= 2
        title_tracking = max(4.2, title_tracking - 0.35)
        f_title = ImageFont.truetype(font_paths["gondor"], title_size)

    # Auto-size subtitle cleanly so long scene descriptions never overflow
    sub_size = 28
    sub_tracking = 4.6
    f_sub = ImageFont.truetype(font_paths["serif"], sub_size)
    while sub_size > 19 and tracked_text_width(draw, spec.subtitle, f_sub, sub_tracking) > (max_width + 70):
        sub_size -= 1
        sub_tracking = max(2.4, sub_tracking - 0.25)
        f_sub = ImageFont.truetype(font_paths["serif"], sub_size)

    title_w = tracked_text_width(draw, spec.nameplate, f_title, title_tracking)

    eyebrow_y = cy - 122
    rule_y = cy - 68
    title_y = cy - 34
    sub_y = cy + title_size * 0.94 + 14
    foot_rule_y = sub_y + 62
    plate_y = foot_rule_y + 20

    # 1. Eyebrow
    draw_tracked_text(
        draw,
        cx,
        eyebrow_y,
        "MIDDLE EARTH  —  THE WHITE CITY",
        f_eyebrow,
        (*MARBLE_LIGHT, 232),
        tracking=6.8,
    )

    # 2. Thin sterling-silver divider rule with small star/diamond flourish
    rule_half = min(max(title_w * 0.36, 180), 360)
    draw.line([(cx - rule_half, rule_y), (cx - 20, rule_y)], fill=(*MARBLE_LIGHT, 195), width=2)
    draw.line([(cx + 20, rule_y), (cx + rule_half, rule_y)], fill=(*MARBLE_LIGHT, 195), width=2)
    draw.line([(cx - rule_half - 58, rule_y), (cx - rule_half, rule_y)], fill=(*STEEL_SILVER, 75), width=1)
    draw.line([(cx + rule_half, rule_y), (cx + rule_half + 58, rule_y)], fill=(*STEEL_SILVER, 75), width=1)
    # Small flank dots + central 4-point star flourish
    draw.ellipse([cx - 32, rule_y - 2, cx - 28, rule_y + 2], fill=(*MOONLIGHT, 200))
    draw.ellipse([cx + 28, rule_y - 2, cx + 32, rule_y + 2], fill=(*MOONLIGHT, 200))
    draw_star_flourish(draw, cx, rule_y, 9.5)

    # 3. Large Character / Subject Title in crisp silver-white #F8FAFC
    draw_tracked_text(
        draw,
        cx,
        title_y + 3,
        spec.nameplate,
        f_title,
        (*MOONLIGHT, 42),
        tracking=title_tracking,
    )
    draw_tracked_text(
        draw,
        cx,
        title_y,
        spec.nameplate,
        f_title,
        (*SILVER_WHITE, 250),
        tracking=title_tracking,
    )

    # 4. Concise Scene Description Subtitle
    draw_tracked_text(
        draw,
        cx,
        sub_y,
        spec.subtitle,
        f_sub,
        (*MARBLE_LIGHT, 224),
        tracking=sub_tracking,
    )

    # 5. Subtle closing marble hairline & Roman plate numeral
    bot_half = 96
    draw.line([(cx - bot_half, foot_rule_y), (cx + bot_half, foot_rule_y)], fill=(*MUTED_STONE, 130), width=1)
    draw_tracked_text(
        draw,
        cx,
        plate_y,
        f"PLATE {plate_numeral}  •  MINAS TIRITH ARCHIVE",
        f_plate,
        (*STEEL_SILVER, 175),
        tracking=3.2,
    )


def draw_engraved_nameplate(
    img: Image.Image,
    cx: float,
    top_y: float,
    plate_w: float,
    title: str,
    subtitle: str,
    f_title: ImageFont.FreeTypeFont,
    f_sub: ImageFont.FreeTypeFont,
) -> None:
    """Engraved Minas Tirith marble-and-silver nameplate beneath each colonnade lancet."""
    draw = ImageDraw.Draw(img)
    pad_h = 62
    x0 = cx - plate_w / 2.0
    x1 = cx + plate_w / 2.0
    y0 = top_y
    y1 = top_y + pad_h

    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=4,
        fill=(10, 13, 19, 230),
        outline=(100, 116, 139, 145),
        width=1,
    )
    draw.line([(x0 + 20, y0 + 1), (x1 - 20, y0 + 1)], fill=(*MARBLE_LIGHT, 165), width=1)
    for rx, ry in [(x0 + 11, (y0 + y1) / 2), (x1 - 11, (y0 + y1) / 2)]:
        draw.polygon(
            [(rx, ry - 4), (rx + 4, ry), (rx, ry + 4), (rx - 4, ry)],
            fill=(*MOONLIGHT, 180),
        )

    # Trim subtitle neatly if needed for narrow colonnade plates
    short_sub = subtitle.split("  •  ")[0] if tracked_text_width(draw, subtitle, f_sub, 1.4) > (plate_w - 64) else subtitle
    draw_tracked_text(draw, cx, y0 + 11, title, f_title, (*SILVER_WHITE, 244), tracking=2.4)
    draw_tracked_text(draw, cx, y0 + 38, short_sub, f_sub, (*STEEL_SILVER, 224), tracking=1.4)


def compose_plate(
    orig_dir: Path,
    refined_dir: Path,
    specs: list[ArtSpec],
    out_path: Path,
    preview_path: Path | None,
    tmp_dir: Path,
    fonts: dict[str, ImageFont.FreeTypeFont],
    font_paths: dict[str, str],
    solo_index: int | None = None,
    collage_title: str | None = None,
    collage_subtitle: str | None = None,
) -> None:
    count = len(specs)
    windows: list[dict] = []
    is_solo = (count == 1)

    # Load images first so we compute EXACT natural aspect ratios (zero stretch, zero crop)
    loaded_images: list[Image.Image] = []
    for sp in specs:
        p = load_artwork_path(sp, orig_dir, refined_dir)
        with Image.open(p) as raw:
            loaded_images.append(raw.convert("RGB"))

    if is_solo:
        assert solo_index is not None
        align_left = (solo_index % 2 == 1)
        im = loaded_images[0]
        src_w, src_h = im.size
        aspect = src_w / src_h  # 0.500 (1:2) or 0.5625 (9:16)

        art_h = 1320 if aspect < 0.53 else 1300
        art_w = int(round(art_h * aspect))  # 660 for 1:2, 731 for 9:16
        arch_h = 176
        y_art = 336  # y_apex = 160, apex finial top ~107px (>60px Waybar clearance)
        side_margin = 295 if aspect < 0.53 else 270
        x0 = float(side_margin) if align_left else float(W - side_margin - art_w)
        windows.append({
            "x": x0, "y_art": y_art, "art_w": art_w, "art_h": art_h,
            "arch_h": arch_h, "spec": specs[0], "img": im,
        })
    elif count == 2:
        # Diptych colonnade with >=66px top Waybar clearance
        art_h = 1170
        arch_h = 152
        gap = 216
        widths = [int(round(art_h * (im.size[0] / im.size[1]))) for im in loaded_images]
        total_w = sum(widths) + gap
        cur_x = (W - total_w) / 2.0
        y_art = 368  # y_apex = 216, apex finial top ~163px; header at y=68..118
        for im, w_i, sp in zip(loaded_images, widths, specs):
            windows.append({
                "x": cur_x, "y_art": y_art, "art_w": w_i, "art_h": art_h,
                "arch_h": arch_h, "spec": sp, "img": im,
            })
            cur_x += w_i + gap
    else:
        # Triptych colonnade with >=66px top Waybar clearance
        art_h = 1126
        gap = 150
        widths = [int(round(art_h * (im.size[0] / im.size[1]))) for im in loaded_images]
        total_w = sum(widths) + 2 * gap
        cur_x = (W - total_w) / 2.0
        for i, (im, w_i, sp) in enumerate(zip(loaded_images, widths, specs)):
            is_center = (i == 1)
            arch_h = 154 if is_center else 138
            y_art = 382 if is_center else 396  # center y_apex=228, finial top ~175px
            windows.append({
                "x": cur_x, "y_art": y_art, "art_w": w_i, "art_h": art_h,
                "arch_h": arch_h, "spec": sp, "img": im,
            })
            cur_x += w_i + gap

    # 1. Pure CarbonOLED (#050608) canvas + soft cool moonlight-silver rim glow behind arches
    halo_specs = [
        (
            w["x"] + w["art_w"] / 2.0,
            w["y_art"] + w["art_h"] * 0.44,
            w["art_w"],
            w["art_h"] + w["arch_h"],
            w["spec"],
        )
        for w in windows
    ]
    canvas = build_moonlit_carbon_canvas(halo_specs, is_solo=is_solo)

    # 2. Composite intact stained-glass artworks preserving 100% natural aspect ratio
    for win in windows:
        art_resized = win["img"].resize((int(win["art_w"]), int(win["art_h"])), Image.Resampling.LANCZOS)

        # Soft moonlight-silver edge glow hugging the lancet recess
        glow_pad = 26
        glow_box = Image.new("RGBA", (int(win["art_w"]) + glow_pad * 2, int(win["art_h"]) + glow_pad * 2), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow_box)
        gdraw.rectangle(
            [glow_pad - 5, glow_pad - 5, glow_pad + int(win["art_w"]) + 5, glow_pad + int(win["art_h"]) + 5],
            fill=(*MARBLE_LIGHT, 54),
        )
        glow_box = glow_box.filter(ImageFilter.GaussianBlur(15))
        canvas.alpha_composite(glow_box, (int(round(win["x"])) - glow_pad, int(round(win["y_art"])) - glow_pad))

        canvas.paste(art_resized, (int(round(win["x"])), int(round(win["y_art"]))))

    # 3. Composite crisp SVG carved white-marble & sterling-silver filigree arches
    svg_text = gondor_lancet_svg(windows, is_colonnade=not is_solo)
    frame_layer = render_svg_layer(svg_text, tmp_dir)
    canvas.alpha_composite(frame_layer)

    # 4. Typography & Nameplates
    draw = ImageDraw.Draw(canvas)
    if is_solo:
        assert solo_index is not None
        align_left = (solo_index % 2 == 1)
        win = windows[0]
        if align_left:
            open_left = win["x"] + win["art_w"] + 76
            open_right = W - 110
        else:
            open_left = 110
            open_right = win["x"] - 76
        text_cx = (open_left + open_right) / 2.0
        max_text_w = (open_right - open_left) - 160
        draw_solo_editorial_nameplate(
            canvas,
            cx=text_cx,
            cy=H * 0.495,
            max_width=max_text_w,
            spec=win["spec"],
            plate_numeral=ROMAN[solo_index],
            font_paths=font_paths,
        )
    else:
        for win in windows:
            cx = win["x"] + win["art_w"] / 2.0
            sill_bot = win["y_art"] + win["art_h"] + 32
            plate_w = min(win["art_w"] + 16, 540)
            draw_engraved_nameplate(
                canvas,
                cx=cx,
                top_y=sill_bot + 10,
                plate_w=plate_w,
                title=win["spec"].nameplate,
                subtitle=win["spec"].subtitle,
                f_title=fonts["title_sm"],
                f_sub=fonts["sub_sm"],
            )

        # Top gallery header positioned cleanly below Waybar (>=66px top clearance)
        if collage_title:
            draw_tracked_text(
                draw,
                W / 2.0,
                68,
                f"MIDDLE EARTH — THE WHITE CITY  •  {collage_title}",
                fonts["banner"],
                (*SILVER_WHITE, 232),
                tracking=4.0,
            )
            if collage_subtitle:
                draw_tracked_text(
                    draw,
                    W / 2.0,
                    102,
                    collage_subtitle,
                    fonts["meta"],
                    (*STEEL_SILVER, 210),
                    tracking=2.4,
                )

    # 5. Discreet bottom-corner attribution footer
    has_itsdone = any(sp.artist == "itsdone2000" for sp in specs)
    if has_itsdone:
        credit_text = "ART BY @ITSDONE2000  •  BUILT BY TECHAERIS"
    else:
        credit_text = "BUILT BY TECHAERIS"

    cw = draw.textlength(credit_text, font=fonts["credit"])
    if is_solo and solo_index is not None and (solo_index % 2 == 0):
        draw.text((48, H - 34), credit_text, font=fonts["credit"], fill=(*MUTED_STONE, 175))
    else:
        draw.text((W - 48 - cw, H - 34), credit_text, font=fonts["credit"], fill=(*MUTED_STONE, 175))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_rgb = canvas.convert("RGB")
    final_rgb.save(out_path, format="WEBP", quality=88, method=6)

    if preview_path is not None:
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        thumb = final_rgb.resize((960, 600), Image.Resampling.LANCZOS)
        thumb.save(preview_path, format="WEBP", quality=84, method=6)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 33 Middle Earth - The White City 2880x1800 WebP wallpapers")
    parser.add_argument("--source-dir", type=Path, default=Path("/home/techaeris/Pictures/LOTR Stain"))
    parser.add_argument("--refined-dir", type=Path, default=Path(__file__).resolve().parent.parent / "work" / "refined")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--preview-dir", type=Path, default=None)
    parser.add_argument("--only-plates", type=int, nargs="*", default=None)
    args = parser.parse_args()

    font_paths = {
        "gondor": resolve_font("Copperplate Gothic Bold"),
        "serif": resolve_font("Garamond:style=Bold"),
        "mono": resolve_font("JetBrainsMono Nerd Font:style=Regular"),
    }

    fonts = {
        "title_sm": ImageFont.truetype(font_paths["gondor"], 21),
        "sub_sm": ImageFont.truetype(font_paths["serif"], 15),
        "banner": ImageFont.truetype(font_paths["gondor"], 23),
        "meta": ImageFont.truetype(font_paths["serif"], 17),
        "credit": ImageFont.truetype(font_paths["mono"], 13),
    }

    generated = 0
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)

        for plate_num, key in SOLO_PLATES:
            if args.only_plates and plate_num not in args.only_plates:
                continue
            sp = ARTS[key]
            out_file = args.output_dir / f"{sp.plate_slug}.webp"
            prev_file = (args.preview_dir / f"preview-{sp.plate_slug}.webp") if args.preview_dir else None
            compose_plate(
                args.source_dir,
                args.refined_dir,
                [sp],
                out_file,
                prev_file,
                tmp_dir,
                fonts,
                font_paths,
                solo_index=plate_num,
            )
            generated += 1
            side = "LEFT" if plate_num % 2 == 1 else "RIGHT"
            tag = "@ItsDone2000 (untouched)" if sp.artist == "itsdone2000" else "Techaeris (refined)"
            print(f"  [OK] {out_file.name} [{side}] ({out_file.stat().st_size // 1024} KiB) <- {tag}")

        for col in COLLAGES:
            if args.only_plates and col["num"] not in args.only_plates:
                continue
            sp_list = [ARTS[k] for k in col["keys"]]
            out_file = args.output_dir / f"{col['slug']}.webp"
            prev_file = (args.preview_dir / f"preview-{col['slug']}.webp") if args.preview_dir else None
            compose_plate(
                args.source_dir,
                args.refined_dir,
                sp_list,
                out_file,
                prev_file,
                tmp_dir,
                fonts,
                font_paths,
                collage_title=col["title"],
                collage_subtitle=col["subtitle"],
            )
            generated += 1
            print(f"  [OK] {out_file.name} ({out_file.stat().st_size // 1024} KiB) <- {[s.key for s in sp_list]}")

    print(f"Generated {generated} native 2880x1800 WebP wallpapers in {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
