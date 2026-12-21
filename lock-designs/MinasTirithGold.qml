// Middle Earth - The White City — MinasTirithGold — Gold-Trimmed Minas Tirith Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Anchors a clean CarbonOLED (#050608) Citadel plaque along the bottom-left so
// the Gondor stained-glass lancets stay unobstructed, trimmed with sterling silver
// (#E2E8F0) and sparse Gondor Gold (#D4AF37) accents + Canvas-drawn White Tree crest.
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 4

  readonly property int marginX: Math.round(Math.max(48, width * 0.048))
  readonly property int marginY: Math.round(Math.max(44, height * 0.056))
  readonly property int hudWidth: Math.min(458, Math.round(width * 0.31))

  // Minas Tirith Gold-Trimmed Marble Palette
  readonly property color oledBlack: "#000000"
  readonly property color canvasBg: "#050608"
  readonly property color minasShadow: "#0e1117"
  readonly property color carvedStone: "#161b26"
  readonly property color sterlingWhite: "#f8fafc"
  readonly property color silverMarble: "#e2e8f0"
  readonly property color steelSilver: "#94a3b8"
  readonly property color moonlightBlue: "#7dd3fc"
  readonly property color gondorGold: "#d4af37"
  readonly property color torchGold: "#fbbf24"
  readonly property color mordorCrimson: "#dc2626"
  readonly property color brightCrimson: "#ef4444"
  readonly property color mutedStone: "#64748b"

  readonly property color panelSurface: Qt.rgba(5 / 255, 6 / 255, 8 / 255, 0.91)
  readonly property color inputFill: Qt.rgba(14 / 255, 17 / 255, 23 / 255, 0.96)
  readonly property color softShadow: Qt.rgba(0, 0, 0, 0.88)

  readonly property string displayFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["Copperplate Gothic Bold", "Garamond", "Georgia", "Noto Serif", "Liberation Serif"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "serif"
  }

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "monospace"
  }

  property bool useImperial: true

  function parseWeatherUnit(jsonText) {
    try {
      var cfg = JSON.parse(jsonText)
      if (cfg && Array.isArray(cfg.plugins)) {
        for (var i = 0; i < cfg.plugins.length; i++) {
          var p = cfg.plugins[i]
          if (p && p.id === "io.github.sirjul1337.lock-explorer" && typeof p.weatherUnit === "string") {
            var pu = p.weatherUnit.toLowerCase()
            if (pu === "metric" || pu === "c") return false
            if (pu === "imperial" || pu === "f") return true
          }
        }
      }
      var layout = cfg && cfg.bar && cfg.bar.layout
      if (layout && typeof layout === "object") {
        var zones = Object.keys(layout)
        for (var z = 0; z < zones.length; z++) {
          var list = layout[zones[z]]
          if (!Array.isArray(list)) continue
          for (var j = 0; j < list.length; j++) {
            var entry = list[j]
            if (entry && entry.id === "omarchy.weather" && typeof entry.unit === "string") {
              var u = entry.unit.toLowerCase()
              if (u === "metric") return false
              if (u === "imperial") return true
            }
          }
        }
      }
    } catch (e) {}
    return true
  }

  CappedFile {
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
    maxBytes: 65536
    onLoaded: lock.useImperial = lock.parseWeatherUnit(text())
  }

  LiveWeather {
    id: weather
    lock: lock
  }

  readonly property string weatherTemp: weather.current
    ? (lock.useImperial ? weather.current.temp_F + "°F" : weather.current.temp_C + "°C")
    : ""
  readonly property string weatherDisplay: weatherTemp.length > 0
    ? (weather.condition.length > 0 ? weatherTemp + "  •  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Active Middle Earth - The White City Wallpaper
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.03
    dim: 0.16
    contrast: 0.05
    vignette: true
    vignetteTop: 0.24
    vignetteMiddle: 0.05
    vignetteBottom: 0.36
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Bottom-Left Gold-Trimmed Minas Tirith Citadel Plaque
  Rectangle {
    id: hudCard
    anchors.left: parent.left
    anchors.bottom: parent.bottom
    anchors.leftMargin: lock.marginX
    anchors.bottomMargin: lock.marginY
    width: lock.hudWidth
    height: hudCol.implicitHeight + 48
    radius: 4
    color: lock.panelSurface
    border.width: 1
    border.color: "#2b2a24"

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.84
      shadowVerticalOffset: 10
    }

    // Left 4px Citadel Spine (Sterling Silver -> sparse Gondor Gold -> Steel Silver)
    Column {
      anchors.left: parent.left
      anchors.top: parent.top
      anchors.bottom: parent.bottom
      width: 4
      spacing: 0

      Rectangle { width: 4; height: parent.height * 0.52; color: lock.sterlingWhite }
      Rectangle { width: 4; height: parent.height * 0.30; color: lock.gondorGold }
      Rectangle { width: 4; height: parent.height * 0.18; color: lock.moonlightBlue }
    }

    Column {
      id: hudCol
      anchors.left: parent.left
      anchors.right: parent.right
      anchors.verticalCenter: parent.verticalCenter
      anchors.leftMargin: 24
      anchors.rightMargin: 22
      spacing: 11

      // Header row with Canvas-drawn White Tree & Gold Crown Crest
      Row {
        visible: !lock.hideTime
        spacing: 12

        Canvas {
          id: crestCanvas
          width: 44
          height: 44
          anchors.verticalCenter: parent.verticalCenter
          onPaint: {
            var ctx = getContext("2d")
            ctx.clearRect(0, 0, width, height)
            var cx = 22, cy = 22

            // Subtle Gondor Gold & Moonlight radial aura
            var g = ctx.createRadialGradient(cx, cy, 3, cx, cy, 20)
            g.addColorStop(0.0, "rgba(212, 175, 55, 0.28)")
            g.addColorStop(0.65, "rgba(125, 211, 252, 0.12)")
            g.addColorStop(1.0, "rgba(5, 6, 8, 0.0)")
            ctx.fillStyle = g
            ctx.fillRect(0, 0, width, height)

            // Pointed Gondor shield outline in sparse #D4AF37 gold
            ctx.beginPath()
            ctx.moveTo(cx, 3)
            ctx.quadraticCurveTo(38, 10, 38, 22)
            ctx.lineTo(38, 33)
            ctx.lineTo(cx, 41)
            ctx.lineTo(6, 33)
            ctx.lineTo(6, 22)
            ctx.quadraticCurveTo(6, 10, cx, 3)
            ctx.closePath()
            ctx.fillStyle = "#0e1117"
            ctx.fill()
            ctx.strokeStyle = "#d4af37"
            ctx.lineWidth = 1.5
            ctx.stroke()

            // Mini White Tree of Gondor in Sterling Silver
            ctx.strokeStyle = "#f8fafc"
            ctx.lineWidth = 1.5
            ctx.lineCap = "round"
            ctx.beginPath()
            ctx.moveTo(cx, 33)
            ctx.lineTo(cx, 17)
            ctx.stroke()

            ctx.lineWidth = 1.2
            ctx.beginPath()
            ctx.moveTo(cx, 26)
            ctx.quadraticCurveTo(cx - 5, 23, cx - 8, 19)
            ctx.moveTo(cx, 26)
            ctx.quadraticCurveTo(cx + 5, 23, cx + 8, 19)
            ctx.moveTo(cx, 22)
            ctx.quadraticCurveTo(cx - 3, 18, cx - 5, 15)
            ctx.moveTo(cx, 22)
            ctx.quadraticCurveTo(cx + 3, 18, cx + 5, 15)
            ctx.stroke()

            // Crown star above tree in Gondor Gold
            ctx.fillStyle = "#d4af37"
            ctx.beginPath()
            ctx.moveTo(cx, 8)
            ctx.lineTo(cx + 2.4, 11.2)
            ctx.lineTo(cx, 14.4)
            ctx.lineTo(cx - 2.4, 11.2)
            ctx.closePath()
            ctx.fill()
          }
        }

        Column {
          anchors.verticalCenter: parent.verticalCenter
          spacing: 2

          Text {
            text: lock.fingerprintConfigured
              ? lock.fingerprintHint(lock.tr("BIOMETRIC VERIFIED")).toUpperCase()
              : "MINAS TIRITH  //  THE WHITE TOWER"
            textFormat: Text.PlainText
            color: lock.gondorGold
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.74)
            font.weight: Font.Bold
            font.letterSpacing: 2.2
          }

          Text {
            text: "MIDDLE EARTH  •  THE WHITE CITY"
            textFormat: Text.PlainText
            color: lock.silverMarble
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.68)
            font.weight: Font.Medium
            font.letterSpacing: 1.8
          }
        }
      }

      // Sterling-Silver Clock with subtle Gondor Gold trim below
      Text {
        visible: !lock.hideTime
        width: parent.width
        text: lock.clock("HH:mm")
        textFormat: Text.PlainText
        color: lock.sterlingWhite
        font.family: lock.displayFont
        font.pixelSize: Math.round(Style.font.baseSize * 5.2)
        font.weight: Font.Bold
        font.letterSpacing: 3
        minimumPixelSize: 28
        fontSizeMode: Text.HorizontalFit
        lineHeight: 0.92
      }

      // Gold-Trimmed Marble Divider
      Row {
        visible: !lock.hideTime
        spacing: 5
        Rectangle { width: 112; height: 2; color: lock.gondorGold }
        Rectangle { width: 46; height: 2; color: lock.silverMarble }
        Rectangle { width: 24; height: 2; color: lock.moonlightBlue }
      }

      // Date + Weather readout
      Column {
        visible: !lock.hideTime
        spacing: 3

        Text {
          text: (lock.date("ddd") + "  •  " + lock.date("d MMM yyyy")).toUpperCase()
          textFormat: Text.PlainText
          color: lock.silverMarble
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.82)
          font.weight: Font.Medium
          font.letterSpacing: 2.0
        }

        Text {
          visible: lock.weatherDisplay.length > 0
          text: lock.weatherDisplay
          textFormat: Text.PlainText
          color: lock.gondorGold
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.76)
          font.weight: Font.Medium
          font.letterSpacing: 1.6
        }
      }

      // Passcode input
      PasswordField {
        id: field
        lock: lock
        width: parent.width
        height: 44
        radius: 4
        outlineThickness: 2
        showLockGlyph: true
        shakeOnFail: true
        textAlignment: TextInput.AlignLeft
        placeholder: lock.tr("SPEAK FRIEND // PASSCODE")
        color: lock.inputFill
        textColor: lock.sterlingWhite
        mutedColor: lock.mutedStone
        accentColor: lock.gondorGold
        errorColor: lock.brightCrimson
        outlineColor: lock.activeInput ? lock.gondorGold : lock.carvedStone
        outlineErrorColor: lock.mordorCrimson
      }

      Binding {
        target: field.input
        property: "color"
        value: field.revealed ? lock.sterlingWhite : lock.torchGold
      }

      // Footer
      Text {
        opacity: lock.snapshotMode ? 0 : 0.86
        text: lock.failedAttempts > 0
          ? lock.tr(lock.failedAttempts === 1 ? "WHITE TOWER WARD: 1 FAILED ATTEMPT" : "WHITE TOWER WARD: %1 FAILED ATTEMPTS").arg(lock.failedAttempts)
          : (lock.userName.toUpperCase() + "  •  ET EÄRELLO ENDORENNA UTÚLIEN")
        textFormat: Text.PlainText
        color: lock.failedAttempts > 0 ? lock.brightCrimson : lock.mutedStone
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.68)
        font.weight: Font.Medium
        font.letterSpacing: 1.4
      }
    }
  }
}
