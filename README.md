<div align="center">

<img src="assets/hero.png" alt="Middle Earth — The White City — A Lord of the Rings Theme for Omarchy 4.6+ Hero Banner" width="100%" />

# Middle Earth - The White City for Omarchy

**A Lord of the Rings Theme — Deep CarbonOLED black (`#050608`) framed by moonlit white marble (`#F8FAFC` / `#E2E8F0`), Andúril steel blue (`#7DD3FC` / `#94A3B8`), and sparse Gondor gold (`#D4AF37` / `#FBBF24`) on Omarchy 4.6+, Arch Linux & Hyprland**

[![Omarchy 4.6+](https://img.shields.io/badge/Omarchy-4.6%2B-7dd3fc?style=for-the-badge&labelColor=050608)](https://omarchy.org/)
[![Mode: Dark OLED](https://img.shields.io/badge/Mode-CarbonOLED%20Dark-e2e8f0?style=for-the-badge&labelColor=050608)](#color-palette--wcag-contrast-matrix)
[![36 Gondor Plates](https://img.shields.io/badge/Wallpapers-36%20Plates%202880%C3%971800-7dd3fc?style=for-the-badge&labelColor=050608)](#36-plate-28801800-stained-glass--minas-tirith-gallery-webp)
[![Hyprland](https://img.shields.io/badge/Hyprland-Silver%20%E2%86%92%20Moonlight%2045%C2%B0-d4af37?style=for-the-badge&labelColor=050608)](https://hyprland.org/)
[![Cursors](https://img.shields.io/badge/Cursors-Anduril-10b981?style=for-the-badge&labelColor=050608)](#custom-cursor-pack--anduril)
[![Art Credit](https://img.shields.io/badge/Stained%20Glass-%40ItsDone2000%20%26%20Techaeris-94a3b8?style=for-the-badge&labelColor=050608)](CREDITS.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-64748b?style=for-the-badge&labelColor=050608)](LICENSE)
[![More Themes](https://img.shields.io/badge/Techaeris-Omarchy%20Themes-7dd3fc?style=for-the-badge&labelColor=050608)](https://techaeris.com/omarchy-themes-github/)

<br />

### Quick One-Line Install (Omarchy 4.6+)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-middle-earth-the-white-city
```

</div>

---

## Design Philosophy

**Middle Earth - The White City** (`middle-earth-the-white-city`) turns an OLED desktop into the moonlit white-marble halls of Minas Tirith lit through backlit cathedral stained glass:

- **CarbonOLED Stone Canvas (`#050608` / `#0E1117`):** Keeps OLED margins pitch black while **Minas Tirith Shadow (`#0E1117`)** elevates panels, cards, and modals and **Sterling Silver (`#F8FAFC` / `#E2E8F0`, `16.2:1+` WCAG AAA)** keeps typography crisp and effortless to read.
- **Moonlit Marble & Andúril Accent Hierarchy:** **Sterling Silver / White Tree (`#F8FAFC` / `#E2E8F0`)** and **Moonlight / Andúril Steel Blue (`#7DD3FC` / `#94A3B8`)** anchor active borders, focus states, and UI highlights; **Gondor Gold / Torchlight (`#D4AF37` / `#FBBF24`)** appears sparingly for warnings and heraldic trim; **Ithilien Emerald (`#10B981`)** and **Mordor Crimson (`#DC2626`)** provide unmistakable semantic diffs and alerts.
- **36 Native `2880×1800` WebP Wallpapers:**
  - **27 Solo Gondor Lancet Plates (`01`–`27`):** Full-bleed backlit stained-glass windows framed inside carved white-marble & sterling-silver filigree lancet arches with a White Tree & Seven Stars tympanum, alternating **left-aligned** (odd) and **right-aligned** (even) with wide-tracked editorial nameplates in the open half.
  - **6 Bonus Minas Tirith Colonnades (`28`–`33`):** 5 triptychs + 1 diptych combining complementary stained-glass windows with `>= 66px` top Waybar clearance.
  - **3 Centered Full-Size Framed Widescreen Plates (`34`–`36`):** Iconic `16:9` panoramic views of Minas Tirith and the Pelennor Fields framed in carved white marble & silver with bottom-center engraved plaques.

Built natively on Omarchy 4.6's `colors.toml` + `shell.toml` template engine—shipping **zero forbidden `.lua` or terminal config overrides**—so both `omarchy-theme-install` and `./install.sh` apply cleanly with zero dropped files.

### What Is Included

- **Omarchy 4.6+ Native Palette ([`colors.toml`](colors.toml)):** Drives `45deg` Sterling Silver → Moonlight Andúril Blue active Hyprland borders, **Ghostty**, **Foot**, **Alacritty**, **Kitty**, **Neovim**, **Helix**, **VS Code**, **Qt**, **Obsidian**, **fcitx5**, and keyboard RGB directly via Omarchy's template engine.
- **Omarchy 4.6+ Shell, Walker, Notifications & Waybar ([`shell.toml`](shell.toml), [`waybar.css`](waybar.css)):** CarbonOLED bar, launcher/Walker, desktop menus, Mako/notifications, OSD, polkit, image picker, and lockscreen styling.
- **System Monitors, Browser, GTK & Strata ([`btop.theme`](btop.theme), [`chromium.theme`](chromium.theme), [`gtk.css`](gtk.css), [`icons.theme`](icons.theme), [`cursor.theme`](cursor.theme), [`strata.toml`](strata.toml)):** Cohesive Moonlit Marble OLED theming across desktop apps.
- **36 Native `2880×1800` WebP Wallpapers ([`backgrounds/`](backgrounds/)):** 27 alternating split-layout solo lancets + 6 Waybar-cleared Minas Tirith colonnades + 3 centered full-size framed widescreen plates.
- **Custom Dual Cursor Pack ([`cursors/Anduril/`](cursors/Anduril/)):** Multi-size XCursor (`24`, `32`, `48` px, 94 entries/symlinks) + native SVG Hyprcursor (`24` `.hlc` archives) featuring sterling-silver blade geometry, obsidian edges, pale-blue `#7DD3FC` tip glow, and an 8-frame rotating White City & Seven Stars orbital spinner.
- **2 Lockscreen Explorer QML Presets ([`lock-designs/WhiteCityMoonlight.qml`](lock-designs/WhiteCityMoonlight.qml) & [`lock-designs/MinasTirithGold.qml`](lock-designs/MinasTirithGold.qml)):** Centered moonlit marble arch with subtle White Tree silhouette & Seven Stars, plus a bottom-left gold-trimmed Minas Tirith Citadel plaque.
- **Fastfetch & Theme Hook ([`fastfetch/config.jsonc`](fastfetch/config.jsonc), [`ascii/middle-earth-the-white-city.txt`](ascii/middle-earth-the-white-city.txt), [`hooks/65-fastfetch-sync`](hooks/65-fastfetch-sync)):** White Tree of Gondor multi-color ASCII emblem synced automatically on `omarchy-theme-set middle-earth-the-white-city`.
- **Custom ASCII Screensaver ([`screensaver/middle-earth-the-white-city.txt`](screensaver/middle-earth-the-white-city.txt)):** Zero-wrap `68×20` White Tree of Gondor pointed-arch ASCII emblem styled for `#F8FAFC`, `#7DD3FC`, and `#D4AF37`.

---

## Desktop Showcase

<div align="center">
  <img src="preview.png" alt="Middle Earth - The White City Desktop Showcase" width="100%" />
  <br />
  <em>Omarchy 4.6+ CarbonOLED desktop featuring Hero Plate 01 (<code>01-aragorn-anduril-white-tree.webp</code>), 45° Sterling Silver → Moonlight Blue active Hyprland border, Ghostty Fastfetch telemetry, and Moonlit Marble Palette Matrix</em>
</div>

---

## Application Launcher, Context Menu & Notifications

<div align="center">
  <img src="assets/launcher-menu-preview.webp" alt="Middle Earth - The White City Application Launcher and Desktop Menu Preview" width="100%" />
  <br />
  <em>Omarchy 4.6+ shell launcher (Walker), context menu, and notification toast styled from <code>shell.toml</code> over Plate 34 (<code>34-minas-tirith-the-white-city.webp</code>)</em>
</div>

---

## Color Palette — WCAG Contrast Matrix

All foreground and semantic accent colors are validated against **CarbonOLED Black (`#050608`)** via `omarchy agent look theme` (`problems: none`).

| Role | Name | Hex | Contrast on `#050608` |
| :--- | :--- | :---: | :---: |
| Canvas / Background (`color0`) | CarbonOLED Black | `#050608` | — |
| Elevated Surface | Minas Tirith Shadow | `#0E1117` | — |
| Primary Accent (`bright_foreground`) | Sterling Silver / White Tree | `#F8FAFC` | `19.7:1` (AAA) |
| Foreground / Ink (`accent`, `color7`) | White Marble Silver | `#E2E8F0` | `16.2:1` (AAA) |
| Secondary Accent (`color4`) | Moonlight / Andúril Steel Blue | `#7DD3FC` | `12.4:1` (AAA) |
| Cool Metal (`color6`) | Steel Silver | `#94A3B8` | `7.2:1` (AAA) |
| Tertiary Accent (`color3`, sparse) | Gondor Gold | `#D4AF37` | `9.8:1` (AAA) |
| Warning / Highlight (`orange`) | Torchlight Amber | `#FBBF24` | `12.1:1` (AAA) |
| Success / Git Diff (`color2`) | Ithilien Emerald | `#10B981` | `8.0:1` (AAA) |
| Error / Urgent Alert (`color1`) | Mordor Crimson | `#DC2626` | `4.4:1` (AA Large / UI) |
| Muted Stone / Inactive Ink (`color8`) | Weathered Marble | `#64748B` | `4.4:1` (AA Large / UI) |
| Hyprland Active Border | Sterling → Moonlight (`45deg`) | `#E2E8F0` → `#7DD3FC` | — |

---

## 36-Plate `2880×1800` Stained-Glass & Minas Tirith Gallery (WebP)

Select benchmark stained-glass artworks (`itsdone2000_1..6.jpg` — Plates `02`, `04`, `06`, `08`, `10`, `12` and their colonnade appearances) are by **[@ItsDone2000](https://x.com/ItsDone2000)**; the remaining 21 stained-glass plates and all framing, refinement, and compositions are by **Techaeris**. Click any preview to open the full `2880×1800` WebP master.

<div align="center">

#### Hero Plate `01 / 36` — *ARAGORN: HEIR OF ISILDUR • ANDÚRIL BEFORE THE WHITE TREE* (`2880×1800` WebP, Left-Aligned Split)

[![Plate 01 Aragorn](assets/preview-01-aragorn-anduril-white-tree.webp)](backgrounds/01-aragorn-anduril-white-tree.webp)

</div>

### Solo Gondor Lancet Plates (`02`–`27`, Alternating Left/Right Split)

| `PLATE 02 / 36` *(Right • @ItsDone2000)*<br/>*Gandalf & The Balrog* | `PLATE 03 / 36` *(Left • Techaeris)*<br/>*Galadriel — Light of Eärendil* | `PLATE 04 / 36` *(Right • @ItsDone2000)*<br/>*Frodo Baggins — The Ring-Bearer* |
| :---: | :---: | :---: |
| [![Plate 02](assets/preview-02-gandalf-and-the-balrog.webp)](backgrounds/02-gandalf-and-the-balrog.webp) | [![Plate 03](assets/preview-03-galadriel-light-of-earendil.webp)](backgrounds/03-galadriel-light-of-earendil.webp) | [![Plate 04](assets/preview-04-frodo-baggins-ring-bearer.webp)](backgrounds/04-frodo-baggins-ring-bearer.webp) |

| `PLATE 05 / 36` *(Left • Techaeris)*<br/>*Sauron — The Dark Lord* | `PLATE 06 / 36` *(Right • @ItsDone2000)*<br/>*Legolas Greenleaf* | `PLATE 07 / 36` *(Left • Techaeris)*<br/>*Arwen Undómiel — The Evenstar* |
| :---: | :---: | :---: |
| [![Plate 05](assets/preview-05-sauron-the-dark-lord.webp)](backgrounds/05-sauron-the-dark-lord.webp) | [![Plate 06](assets/preview-06-legolas-greenleaf.webp)](backgrounds/06-legolas-greenleaf.webp) | [![Plate 07](assets/preview-07-arwen-undomiel-evenstar.webp)](backgrounds/07-arwen-undomiel-evenstar.webp) |

| `PLATE 08 / 36` *(Right • @ItsDone2000)*<br/>*Bag End — The Shire* | `PLATE 09 / 36` *(Left • Techaeris)*<br/>*Boromir — Horn of Gondor* | `PLATE 10 / 36` *(Right • @ItsDone2000)*<br/>*The Nazgûl — Black Rider* |
| :---: | :---: | :---: |
| [![Plate 08](assets/preview-08-bag-end-the-shire.webp)](backgrounds/08-bag-end-the-shire.webp) | [![Plate 09](assets/preview-09-boromir-horn-of-gondor.webp)](backgrounds/09-boromir-horn-of-gondor.webp) | [![Plate 10](assets/preview-10-the-nazgul-black-rider.webp)](backgrounds/10-the-nazgul-black-rider.webp) |

| `PLATE 11 / 36` *(Left • Techaeris)*<br/>*Gimli, Son of Glóin* | `PLATE 12 / 36` *(Right • @ItsDone2000)*<br/>*Gollum — The Precious* | `PLATE 13 / 36` *(Left • Techaeris)*<br/>*Elrond — Lord of Rivendell* |
| :---: | :---: | :---: |
| [![Plate 11](assets/preview-11-gimli-son-of-gloin.webp)](backgrounds/11-gimli-son-of-gloin.webp) | [![Plate 12](assets/preview-12-gollum-the-precious.webp)](backgrounds/12-gollum-the-precious.webp) | [![Plate 13](assets/preview-13-elrond-lord-of-rivendell.webp)](backgrounds/13-elrond-lord-of-rivendell.webp) |

| `PLATE 14 / 36` *(Right • Techaeris)*<br/>*Faramir — Captain of Ithilien* | `PLATE 15 / 36` *(Left • Techaeris)*<br/>*Samwise Gamgee — The Brave* | `PLATE 16 / 36` *(Right • Techaeris)*<br/>*Witch-King of Angmar* |
| :---: | :---: | :---: |
| [![Plate 14](assets/preview-14-faramir-captain-of-ithilien.webp)](backgrounds/14-faramir-captain-of-ithilien.webp) | [![Plate 15](assets/preview-15-samwise-gamgee-the-brave.webp)](backgrounds/15-samwise-gamgee-the-brave.webp) | [![Plate 16](assets/preview-16-witch-king-of-angmar.webp)](backgrounds/16-witch-king-of-angmar.webp) |

| `PLATE 17 / 36` *(Left • Techaeris)*<br/>*King Théoden — Charge of the Rohirrim* | `PLATE 18 / 36` *(Right • Techaeris)*<br/>*Éowyn — Shieldmaiden of Rohan* | `PLATE 19 / 36` *(Left • Techaeris)*<br/>*Saruman the White — Orthanc* |
| :---: | :---: | :---: |
| [![Plate 17](assets/preview-17-king-theoden-rohirrim.webp)](backgrounds/17-king-theoden-rohirrim.webp) | [![Plate 18](assets/preview-18-eowyn-shieldmaiden-of-rohan.webp)](backgrounds/18-eowyn-shieldmaiden-of-rohan.webp) | [![Plate 19](assets/preview-19-saruman-the-white.webp)](backgrounds/19-saruman-the-white.webp) |

| `PLATE 20 / 36` *(Right • Techaeris)*<br/>*Treebeard — Merry & Pippin* | `PLATE 21 / 36` *(Left • Techaeris)*<br/>*Isildur — Shattering of Narsil* | `PLATE 22 / 36` *(Right • Techaeris)*<br/>*Frodo at Mount Doom* |
| :---: | :---: | :---: |
| [![Plate 20](assets/preview-20-treebeard-merry-and-pippin.webp)](backgrounds/20-treebeard-merry-and-pippin.webp) | [![Plate 21](assets/preview-21-isildur-shattering-of-narsil.webp)](backgrounds/21-isildur-shattering-of-narsil.webp) | [![Plate 22](assets/preview-22-frodo-at-mount-doom.webp)](backgrounds/22-frodo-at-mount-doom.webp) |

| `PLATE 23 / 36` *(Left • Techaeris)*<br/>*Bilbo Baggins — Red Book* | `PLATE 24 / 36` *(Right • Techaeris)*<br/>*King of the Dead — Oathbreakers* | `PLATE 25 / 36` *(Left • Techaeris)*<br/>*Shelob — Cirith Ungol* |
| :---: | :---: | :---: |
| [![Plate 23](assets/preview-23-bilbo-baggins-red-book.webp)](backgrounds/23-bilbo-baggins-red-book.webp) | [![Plate 24](assets/preview-24-king-of-the-dead-oathbreakers.webp)](backgrounds/24-king-of-the-dead-oathbreakers.webp) | [![Plate 25](assets/preview-25-shelob-cirith-ungol.webp)](backgrounds/25-shelob-cirith-ungol.webp) |

| `PLATE 26 / 36` *(Right • Techaeris)*<br/>*Lurtz — White Hand of Saruman* | `PLATE 27 / 36` *(Left • Techaeris)*<br/>*Gothmog — Siege of Minas Tirith* |
| :---: | :---: |
| [![Plate 26](assets/preview-26-lurtz-white-hand.webp)](backgrounds/26-lurtz-white-hand.webp) | [![Plate 27](assets/preview-27-gothmog-siege-of-minas-tirith.webp)](backgrounds/27-gothmog-siege-of-minas-tirith.webp) |

### Bonus Minas Tirith Colonnades (`28`–`33`, Waybar-Cleared Triptychs & Diptych)

| `PLATE 28 / 36` *(Triptych)*<br/>*The Three Hunters* | `PLATE 29 / 36` *(Triptych)*<br/>*Dark Lords & Shadow* | `PLATE 30 / 36` *(Triptych)*<br/>*Light of the Elves* |
| :---: | :---: | :---: |
| [![Plate 28](assets/preview-28-the-three-hunters.webp)](backgrounds/28-the-three-hunters.webp) | [![Plate 29](assets/preview-29-dark-lords-and-shadow.webp)](backgrounds/29-dark-lords-and-shadow.webp) | [![Plate 30](assets/preview-30-light-of-the-elves.webp)](backgrounds/30-light-of-the-elves.webp) |

| `PLATE 31 / 36` *(Triptych)*<br/>*The Ring-Bearers* | `PLATE 32 / 36` *(Triptych)*<br/>*Riders & Kings* | `PLATE 33 / 36` *(Diptych)*<br/>*Fellowship of the Shire* |
| :---: | :---: | :---: |
| [![Plate 31](assets/preview-31-the-ring-bearers.webp)](backgrounds/31-the-ring-bearers.webp) | [![Plate 32](assets/preview-32-riders-and-kings.webp)](backgrounds/32-riders-and-kings.webp) | [![Plate 33](assets/preview-33-fellowship-of-the-shire.webp)](backgrounds/33-fellowship-of-the-shire.webp) |

### Full-Size Centered Framed Widescreen Wallpapers (`34`–`36`)

| `PLATE 34 / 36` *(Widescreen)*<br/>*Minas Tirith — Citadel of the Seven Tiers* | `PLATE 35 / 36` *(Widescreen)*<br/>*The Pelennor Fields — Ride of the Rohirrim* | `PLATE 36 / 36` *(Widescreen)*<br/>*Tower of Ecthelion — Mount Mindolluin* |
| :---: | :---: | :---: |
| [![Plate 34](assets/preview-34-minas-tirith-the-white-city.webp)](backgrounds/34-minas-tirith-the-white-city.webp) | [![Plate 35](assets/preview-35-battle-of-the-pelennor-fields.webp)](backgrounds/35-battle-of-the-pelennor-fields.webp) | [![Plate 36](assets/preview-36-citadel-of-mount-mindolluin.webp)](backgrounds/36-citadel-of-mount-mindolluin.webp) |

See [`CREDITS.md`](CREDITS.md) for the complete 36-plate mapping and source artwork attribution.

---

## Custom Cursor Pack — `Anduril`

<div align="center">
  <img src="assets/cursor-preview.webp" alt="Anduril Custom Cursor Pack Preview" width="100%" />
</div>

The bundled **`Anduril`** cursor pack ships both **multi-size XCursor** (`24`, `32`, `48` px, 94 entries & symlinks) and **native SVG Hyprcursor** (`24` `.hlc` archives) in [`cursors/Anduril/`](cursors/Anduril/) with validated `index.theme` and `manifest.hl` metadata:

- **Pointer (`default` / `left_ptr`):** Sharp sterling-silver (`#F8FAFC` / `#E2E8F0` / `#94A3B8`) forged blade/arrow geometry, dark obsidian (`#050608`) edges, faint pale-blue (`#7DD3FC`) moonlight tip glow, and a subtle `#D4AF37` crossguard accent.
- **Wait / Progress Spinner:** 8-frame rotating White City & Seven Stars orbital spinner cycling `#F8FAFC` → `#7DD3FC` → `#D4AF37`.

```bash
mkdir -p ~/.icons ~/.local/share/icons
cp -a cursors/Anduril ~/.icons/Anduril
cp -a cursors/Anduril ~/.local/share/icons/Anduril
hyprctl setcursor Anduril 24
gsettings set org.gnome.desktop.interface cursor-theme "Anduril"
```

---

## Lockscreen Explorer QML Presets

Two custom QML lockscreen presets are included in [`lock-designs/`](lock-designs/) for **Omarchy Lockscreen Explorer**:

| `WhiteCityMoonlight.qml` — Moonlit Marble Arch | `MinasTirithGold.qml` — Gold-Trimmed Citadel Plaque |
| :---: | :---: |
| ![WhiteCityMoonlight Lockscreen Preview](assets/lockscreen-white-city-moonlight.webp) | ![MinasTirithGold Lockscreen Preview](assets/lockscreen-minas-tirith-gold.webp) |
| Centered Canvas-drawn carved white-marble pointed Gondor arch with a subtle White Tree of Gondor silhouette, Seven Stars, crisp silver-white (`#F8FAFC`) clock typography, and `MELLON // PASSCODE` entry. | Bottom-left CarbonOLED Citadel plaque with sterling-silver typography, sparse Gondor Gold (`#D4AF37`) accents, and a Canvas-drawn White Tree shield crest keeping the desktop artwork unobstructed. |

```bash
mkdir -p ~/.config/omarchy/lock-designs
cp lock-designs/WhiteCityMoonlight.qml lock-designs/MinasTirithGold.qml ~/.config/omarchy/lock-designs/
omarchy-shell lock rescanDesigns
```

---

## Fastfetch Telemetry & Theme Hook

<div align="center">
  <img src="assets/fastfetch-preview.webp" alt="Middle Earth - The White City Fastfetch Preview" width="90%" />
</div>

[`fastfetch/config.jsonc`](fastfetch/config.jsonc) pairs the custom White Tree of Gondor ASCII emblem ([`ascii/middle-earth-the-white-city.txt`](ascii/middle-earth-the-white-city.txt) & [`fastfetch/middle-earth-the-white-city.txt`](fastfetch/middle-earth-the-white-city.txt)) with true-color `#F8FAFC`, `#7DD3FC`, `#D4AF37`, and `#10B981` telemetry. Installing [`hooks/65-fastfetch-sync`](hooks/65-fastfetch-sync) switches Fastfetch automatically whenever you run `omarchy-theme-set middle-earth-the-white-city`.

---

## Custom ASCII Screensaver

<div align="center">
  <img src="assets/screensaver-preview.webp" alt="Middle Earth - The White City Custom ASCII Screensaver Preview" width="88%" />
</div>

[`screensaver/middle-earth-the-white-city.txt`](screensaver/middle-earth-the-white-city.txt) provides zero-wrap `68×20` White Tree of Gondor pointed-arch UTF-8 block art styled for `omarchy-screensaver` / `tte` in `#F8FAFC`, `#7DD3FC`, and `#D4AF37`.

```bash
cp ~/.config/omarchy/branding/screensaver.txt ~/.config/omarchy/branding/screensaver.txt.bak.$(date +%Y%m%d-%H%M%S)
cp screensaver/middle-earth-the-white-city.txt ~/.config/omarchy/branding/screensaver.txt
```

---

## Installation

### Option 1: Omarchy CLI (Recommended)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-middle-earth-the-white-city
```

### Option 2: Full Local Install (Includes Hooks, Lockscreen QML Presets, Screensaver, Strata Palette & Optional `Anduril` Cursors)

```bash
git clone https://github.com/techaeris/omarchy-theme-middle-earth-the-white-city.git
cd omarchy-theme-middle-earth-the-white-city
./install.sh --install-cursor
omarchy-theme-set middle-earth-the-white-city
```

### Using Tern?

This theme works automatically with **[Omarchy for Tern](https://github.com/acrogenesis/tern-omarchy)** by [@acrogenesis](https://github.com/acrogenesis). Install the plugin once inside Tern and it will sync your tabs, sidebar, cursor, selection, and all 16 ANSI colors live whenever you switch Omarchy themes:

```bash
tern plugin install github.com/acrogenesis/tern-omarchy
```

---

## Credits & License

- **Select Source Stained-Glass Artwork (`itsdone2000_*`):** **[@ItsDone2000](https://x.com/ItsDone2000)**
- **Remaining Stained-Glass Plates, Optical Glass Refinement, Framing Pipeline, `Anduril` Cursors, QML Lockscreens, Fastfetch, Screensaver & Theme Build:** **Alex Hernandez / Techaeris**
- Released under the **MIT License** (see [`LICENSE`](LICENSE)). See [`CREDITS.md`](CREDITS.md) for the complete 36-plate index and artwork attribution.

---

<div align="center">

Explore more custom Omarchy themes at **[techaeris.com/omarchy-themes-github](https://techaeris.com/omarchy-themes-github/)**

</div>
