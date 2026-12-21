#!/usr/bin/env bash
set -euo pipefail

# Omarchy 4.6+ "Middle Earth - The White City" (`middle-earth-the-white-city`)
# Safe & idempotent local installer: backs up existing installation before copying,
# installs companion GTK/Fastfetch hooks, Lockscreen QML presets, Screensaver link,
# Strata palette, and installs the bundled `Anduril` dual cursor pack when
# `--install-cursor` is passed.

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
THEME_SLUG="middle-earth-the-white-city"
THEME_DEST="$HOME/.config/omarchy/themes/$THEME_SLUG"
HOOK_DIR="$HOME/.config/omarchy/hooks/theme-set.d"
STRATA_THEMES_DIR="$HOME/.config/strata/themes"
LOCK_DESIGNS_DIR="$HOME/.config/omarchy/lock-designs"
BRANDING_DIR="$HOME/.config/omarchy/branding"
CURSOR_NAME="Anduril"
CURSOR_SIZE="24"
FALLBACK_CURSOR="Adwaita"
INSTALL_CURSOR=false

for arg in "$@"; do
  case "$arg" in
    --install-cursor) INSTALL_CURSOR=true ;;
  esac
done

echo "==> Installing Middle Earth - The White City for Omarchy 4.6+..."

mkdir -p "$HOME/.config/omarchy/themes"

if [[ -d "$THEME_DEST" ]]; then
  BACKUP="${THEME_DEST}.bak.$(date +%Y%m%d-%H%M%S)"
  echo "    Existing theme found — backing up to $BACKUP"
  mv "$THEME_DEST" "$BACKUP"
fi

mkdir -p "$THEME_DEST/backgrounds"

# Copy core Omarchy 4.6 native theme files (zero forbidden .lua or terminal config overrides)
for f in colors.toml shell.toml btop.theme chromium.theme icons.theme cursor.theme gtk.css waybar.css strata.toml preview.png; do
  if [[ -f "$SCRIPT_DIR/$f" ]]; then
    cp "$SCRIPT_DIR/$f" "$THEME_DEST/$f"
  fi
done

# Copy bundled Fastfetch, ASCII art & Screensaver into theme directory
for sub in fastfetch ascii screensaver; do
  if [[ -d "$SCRIPT_DIR/$sub" ]]; then
    mkdir -p "$THEME_DEST/$sub"
    cp "$SCRIPT_DIR/$sub/"* "$THEME_DEST/$sub/"
  fi
done

# Copy all 33 native 2880x1800 Gondor lancet WebP wallpapers
for img in "$SCRIPT_DIR/backgrounds/"*; do
  [[ -f "$img" ]] && cp "$img" "$THEME_DEST/backgrounds/"
done
echo "    Installed $(find "$THEME_DEST/backgrounds" -maxdepth 1 -type f | wc -l) wallpapers into $THEME_DEST/backgrounds/"

# Install GTK 3/4 and Fastfetch theme-set sync hooks
mkdir -p "$HOOK_DIR"
for hook in 60-gtk-css-sync 65-fastfetch-sync; do
  if [[ -f "$SCRIPT_DIR/hooks/$hook" ]]; then
    cp "$SCRIPT_DIR/hooks/$hook" "$HOOK_DIR/$hook"
    chmod +x "$HOOK_DIR/$hook"
    echo "    Installed hook to $HOOK_DIR/$hook"
  fi
done

# Install standalone Strata palette if Strata is installed or configured
if command -v strata >/dev/null 2>&1 || [[ -d "$HOME/.config/strata" ]]; then
  mkdir -p "$STRATA_THEMES_DIR"
  cp "$SCRIPT_DIR/strata.toml" "$STRATA_THEMES_DIR/$THEME_SLUG.toml"
  echo "    Installed Strata standalone palette to $STRATA_THEMES_DIR/$THEME_SLUG.toml"
fi

# Install Lockscreen Explorer QML presets
if [[ -d "$SCRIPT_DIR/lock-designs" ]]; then
  mkdir -p "$LOCK_DESIGNS_DIR"
  cp "$SCRIPT_DIR/lock-designs/"*.qml "$LOCK_DESIGNS_DIR/"
  echo "    Installed Lockscreen Explorer QML presets into $LOCK_DESIGNS_DIR/"
  if command -v omarchy-shell >/dev/null 2>&1; then
    omarchy-shell lock rescanDesigns >/dev/null 2>&1 || true
  fi
fi

# Link custom White Tree of Gondor screensaver
if [[ -f "$SCRIPT_DIR/screensaver/$THEME_SLUG.txt" ]]; then
  mkdir -p "$BRANDING_DIR"
  if [[ -f "$BRANDING_DIR/screensaver.txt" && ! -L "$BRANDING_DIR/screensaver.txt" ]]; then
    cp "$BRANDING_DIR/screensaver.txt" "$BRANDING_DIR/screensaver.txt.bak.$(date +%Y%m%d-%H%M%S)"
  fi
  ln -sfn "$SCRIPT_DIR/screensaver/$THEME_SLUG.txt" "$BRANDING_DIR/screensaver.txt"
  echo "    Linked screensaver to $BRANDING_DIR/screensaver.txt"
fi

verify_cursor_dir() {
  local dir="$1"
  local essential=(
    default left_ptr pointer text wait progress arrow crosshair help move
    not-allowed grab grabbing hand1 hand2 col-resize row-resize
  )
  for mf in index.theme manifest.hl; do
    [[ -s "$dir/$mf" ]] || return 1
  done
  [[ "$(find "$dir" -type f -empty | wc -l)" -eq 0 ]] || return 1
  local name target ftype
  for name in "${essential[@]}"; do
    [[ -e "$dir/cursors/$name" ]] || return 1
    target="$(realpath -e "$dir/cursors/$name" 2>/dev/null || true)"
    [[ -n "$target" && -r "$target" && -s "$target" ]] || return 1
    if command -v file >/dev/null 2>&1; then
      ftype="$(file -b "$target" 2>/dev/null || true)"
      [[ "$ftype" == *"Xcursor"* ]] || return 1
    fi
  done
  local hlc_count=0
  for hlc in "$dir/hyprcursors/"*.hlc; do
    [[ -r "$hlc" && -s "$hlc" ]] || return 1
    hlc_count=$((hlc_count + 1))
  done
  [[ "$hlc_count" -ge 10 ]] || return 1
  return 0
}

if [[ "$INSTALL_CURSOR" == "true" && -d "$SCRIPT_DIR/cursors/$CURSOR_NAME" ]]; then
  echo "==> Installing $CURSOR_NAME cursor theme to ~/.icons and ~/.local/share/icons..."
  for base in "$HOME/.icons" "$HOME/.local/share/icons"; do
    mkdir -p "$base"
    rm -rf "$base/$CURSOR_NAME"
    cp -a "$SCRIPT_DIR/cursors/$CURSOR_NAME" "$base/$CURSOR_NAME"
    find "$base/$CURSOR_NAME" -type d -exec chmod 755 {} +
    find "$base/$CURSOR_NAME" -type f -exec chmod 644 {} +
  done
  if verify_cursor_dir "$HOME/.icons/$CURSOR_NAME" && verify_cursor_dir "$HOME/.local/share/icons/$CURSOR_NAME"; then
    echo "    [OK] Verified $CURSOR_NAME cursor pack."
    if command -v hyprctl >/dev/null 2>&1; then
      hyprctl setcursor "$CURSOR_NAME" "$CURSOR_SIZE" >/dev/null 2>&1 || hyprctl setcursor "$FALLBACK_CURSOR" "$CURSOR_SIZE" >/dev/null 2>&1 || true
    fi
  else
    echo "    [WARN] Validation failed for $CURSOR_NAME; keeping active cursor untouched." >&2
  fi
else
  echo "    [INFO] Live cursor theme left untouched. Pass --install-cursor to install & switch to $CURSOR_NAME."
fi

echo ""
echo "Middle Earth - The White City installed cleanly to: $THEME_DEST"
echo ""
echo "To activate the theme:"
echo "  1. Run:   omarchy-theme-set middle-earth-the-white-city"
echo "  2. Or:    omarchy theme set \"Middle Earth - The White City\""
echo "  3. Cursors: ./install.sh --install-cursor"
