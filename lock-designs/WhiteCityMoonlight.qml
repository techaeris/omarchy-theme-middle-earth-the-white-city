// Middle Earth - The White City — WhiteCityMoonlight — Moonlit Marble & White Tree Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Features a Canvas-drawn carved white-marble & sterling-silver pointed Gondor arch
// over CarbonOLED black (#050608) with a subtle White Tree of Gondor & Seven Stars
// silhouette, crisp silver-white (#F8FAFC) clock typography, pale Andúril blue
// (#7DD3FC) highlights, live weather, and Mordor Crimson (#DC2626) failed-attempt alerts.
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 4

  // Moonlit Marble on CarbonOLED Palette
  readonly property color oledBlack: "#000000"
  readonly property color canvasBg: "#050608"
  readonly property color minasShadow: "#0e1117"
  readonly property color carvedStone: "#161b26"
  readonly property color sterlingWhite: "#f8fafc"
  readonly property color silverMarble: "#e2e8f0"
  readonly property color paleMarble: "#cbd5e1"
  readonly property color steelSilver: "#94a3b8"
  readonly property color moonlightBlue: "#7dd3fc"
  readonly property color gondorGold: "#d4af37"
  readonly property color ithilienEmerald: "#10b981"
  readonly property color mordorCrimson: "#dc2626"
  readonly property color brightCrimson: "#ef4444"
  readonly property color mutedStone: "#64748b"

  readonly property color inputFill: Qt.rgba(14 / 255, 17 / 255, 23 / 255, 0.95)
  readonly property color softShadow: Qt.rgba(0, 0, 0, 0.90)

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
    blur: 0.04
    dim: 0.26
    contrast: 0.05
    vignette: true
    vignetteTop: 0.38
    vignetteMiddle: 0.10
    vignetteBottom: 0.46
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Centered Moonlit Marble Pointed Arch with Subtle White Tree Silhouette
  Item {
    id: gondorArch
    visible: !lock.hideTime
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.bottom: authStack.top
    anchors.bottomMargin: Math.round(Math.max(26, Math.min(56, lock.height * 0.044)))
    width: Math.max(clockCol.implicitWidth + 230, 640)
    height: clockCol.implicitHeight + 206

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.88
      shadowVerticalOffset: 12
    }

    Canvas {
      id: archCanvas
      anchors.fill: parent
      onPaint: {
        var ctx = getContext("2d")
        ctx.clearRect(0, 0, width, height)

        var cx = width / 2
        var padX = 24
        var topY = 18
        var springY = 136
        var botY = height - 14
        var lx = padX
        var rx = width - padX

        // Soft cool moonlight-silver radial glow behind the White Tree
        var halo = ctx.createRadialGradient(cx, height * 0.42, 16, cx, height * 0.46, width * 0.48)
        halo.addColorStop(0.0, "rgba(226, 232, 240, 0.16)")
        halo.addColorStop(0.42, "rgba(125, 211, 252, 0.09)")
        halo.addColorStop(1.0, "rgba(5, 6, 8, 0.0)")
        ctx.fillStyle = halo
        ctx.fillRect(0, 0, width, height)

        function traceArch(inset) {
          var ilx = lx + inset
          var irx = rx - inset
          var itop = topY + inset * 1.15
          var ibot = botY - inset * 0.5
          var cY = itop + (springY - itop) * 0.34
          ctx.beginPath()
          ctx.moveTo(ilx, ibot)
          ctx.lineTo(ilx, springY)
          ctx.quadraticCurveTo(ilx, cY, cx, itop)
          ctx.quadraticCurveTo(irx, cY, irx, springY)
          ctx.lineTo(irx, ibot)
          ctx.closePath()
        }

        // CarbonOLED arch panel fill
        traceArch(0)
        ctx.fillStyle = "rgba(5, 6, 8, 0.90)"
        ctx.fill()

        // Carved marble outer arch molding
        ctx.strokeStyle = "#475569"
        ctx.lineWidth = 5.5
        ctx.stroke()

        // Sterling-silver inner filigree arch rim
        traceArch(8)
        var rimGrad = ctx.createLinearGradient(0, topY, 0, botY)
        rimGrad.addColorStop(0.0, "#f8fafc")
        rimGrad.addColorStop(0.45, "#cbd5e1")
        rimGrad.addColorStop(1.0, "#7dd3fc")
        ctx.strokeStyle = rimGrad
        ctx.lineWidth = 1.9
        ctx.stroke()

        // Delicate filigree inner hairline
        traceArch(16)
        ctx.strokeStyle = "rgba(203, 213, 225, 0.22)"
        ctx.lineWidth = 1.0
        ctx.stroke()

        // Subtle White Tree of Gondor silhouette watermark behind the clock
        ctx.save()
        ctx.strokeStyle = "rgba(248, 250, 252, 0.10)"
        ctx.lineCap = "round"
        var treeBaseY = botY - 26
        var treeTopY = topY + 62
        // Trunk
        ctx.lineWidth = 4.2
        ctx.beginPath()
        ctx.moveTo(cx, treeBaseY)
        ctx.lineTo(cx, treeTopY + 34)
        ctx.stroke()
        // Sweeping symmetric silver boughs
        var branches = [
          [treeTopY + 128, 128, treeTopY + 64, 2.4],
          [treeTopY + 102, 102, treeTopY + 38, 2.1],
          [treeTopY + 76, 72, treeTopY + 20, 1.8],
          [treeTopY + 52, 42, treeTopY + 12, 1.5]
        ]
        for (var b = 0; b < branches.length; b++) {
          var by = branches[b][0], bx = branches[b][1], ty = branches[b][2], bw = branches[b][3]
          ctx.lineWidth = bw
          ctx.beginPath()
          ctx.moveTo(cx, by)
          ctx.quadraticCurveTo(cx - bx * 0.55, by - 14, cx - bx, ty)
          ctx.stroke()
          ctx.beginPath()
          ctx.moveTo(cx, by)
          ctx.quadraticCurveTo(cx + bx * 0.55, by - 14, cx + bx, ty)
          ctx.stroke()
        }
        // Subtle roots
        ctx.lineWidth = 2.0
        ctx.beginPath()
        ctx.moveTo(cx - 46, treeBaseY + 2)
        ctx.quadraticCurveTo(cx, treeBaseY - 12, cx + 46, treeBaseY + 2)
        ctx.stroke()
        ctx.restore()

        // Seven Stars of Gondor arcing in upper lancet apex
        var starYBase = topY + 70
        for (var s = 0; s < 7; s++) {
          var ang = (-150 + s * 20) * Math.PI / 180.0
          var sr = 42
          var sx = cx + Math.cos(ang) * sr
          var sy = starYBase + Math.sin(ang) * sr * 0.65
          var sz = (s === 3) ? 5.2 : 3.4
          ctx.fillStyle = (s === 3) ? "#f8fafc" : "rgba(226, 232, 240, 0.85)"
          ctx.beginPath()
          ctx.moveTo(sx, sy - sz)
          ctx.lineTo(sx + sz * 0.32, sy - sz * 0.32)
          ctx.lineTo(sx + sz, sy)
          ctx.lineTo(sx + sz * 0.32, sy + sz * 0.32)
          ctx.lineTo(sx, sy + sz)
          ctx.lineTo(sx - sz * 0.32, sy + sz * 0.32)
          ctx.lineTo(sx - sz, sy)
          ctx.lineTo(sx - sz * 0.32, sy - sz * 0.32)
          ctx.closePath()
          ctx.fill()
        }

        // Apex sterling-silver star finial
        ctx.fillStyle = "#f8fafc"
        ctx.beginPath()
        ctx.moveTo(cx, topY - 7)
        ctx.lineTo(cx + 5, topY + 2)
        ctx.lineTo(cx, topY + 11)
        ctx.lineTo(cx - 5, topY + 2)
        ctx.closePath()
        ctx.fill()

        // Carved marble bottom sill
        ctx.fillStyle = "#0e1117"
        ctx.fillRect(lx - 10, botY - 4, width - (lx - 10) * 2, 8)
        ctx.strokeStyle = "rgba(203, 213, 225, 0.62)"
        ctx.lineWidth = 1.4
        ctx.beginPath()
        ctx.moveTo(lx, botY - 4)
        ctx.lineTo(rx, botY - 4)
        ctx.stroke()
      }
      onWidthChanged: requestPaint()
      onHeightChanged: requestPaint()
    }

    Column {
      id: clockCol
      anchors.horizontalCenter: parent.horizontalCenter
      anchors.bottom: parent.bottom
      anchors.bottomMargin: 36
      spacing: 10

      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        text: "◆  MIDDLE EARTH  —  THE WHITE CITY  ◆"
        textFormat: Text.PlainText
        color: lock.paleMarble
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.72)
        font.weight: Font.Bold
        font.letterSpacing: 3.2
      }

      // Crisp Sterling-Silver & Moonlight Clock Typography
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 8

        Item {
          width: hhText.implicitWidth
          height: hhText.implicitHeight

          Text {
            x: 0; y: 3
            text: lock.clock("HH")
            textFormat: Text.PlainText
            color: lock.moonlightBlue
            opacity: 0.34
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.2)
            font.weight: Font.Bold
            font.letterSpacing: 4
          }
          Text {
            id: hhText
            text: lock.clock("HH")
            textFormat: Text.PlainText
            color: lock.sterlingWhite
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.2)
            font.weight: Font.Bold
            font.letterSpacing: 4
          }
        }

        Text {
          text: ":"
          textFormat: Text.PlainText
          color: lock.moonlightBlue
          font.family: lock.displayFont
          font.pixelSize: Math.round(Style.font.baseSize * 5.8)
          font.weight: Font.Bold
          anchors.verticalCenter: parent.verticalCenter
          anchors.verticalCenterOffset: -4
        }

        Item {
          width: mmText.implicitWidth
          height: mmText.implicitHeight

          Text {
            x: 0; y: 3
            text: lock.clock("mm")
            textFormat: Text.PlainText
            color: lock.steelSilver
            opacity: 0.36
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.2)
            font.weight: Font.Bold
            font.letterSpacing: 4
          }
          Text {
            id: mmText
            text: lock.clock("mm")
            textFormat: Text.PlainText
            color: lock.silverMarble
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.2)
            font.weight: Font.Bold
            font.letterSpacing: 4
          }
        }
      }

      // Sterling-silver & moonlight divider bar
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 6

        Rectangle { width: 86; height: 2; color: lock.sterlingWhite }
        Rectangle { width: 48; height: 2; color: lock.moonlightBlue }
        Rectangle { width: 32; height: 2; color: lock.steelSilver }
      }

      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 4
        text: (lock.date("dddd") + "  •  " + lock.date("MMM d, yyyy")).toUpperCase()
        textFormat: Text.PlainText
        color: lock.silverMarble
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.84)
        font.weight: Font.Medium
        font.letterSpacing: 2.4
      }

      Text {
        visible: lock.weatherDisplay.length > 0
        anchors.horizontalCenter: parent.horizontalCenter
        text: lock.weatherDisplay
        textFormat: Text.PlainText
        color: lock.moonlightBlue
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.78)
        font.weight: Font.Medium
        font.letterSpacing: 2.0
      }
    }
  }

  // 3. Passcode Field & Status
  Column {
    id: authStack
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: Math.round(lock.height * 0.24)
    spacing: 14

    PasswordField {
      id: field
      lock: lock
      anchors.horizontalCenter: parent.horizontalCenter
      width: 382
      height: 48
      radius: 4
      outlineThickness: 2
      showLockGlyph: false
      shakeOnFail: true
      textAlignment: TextInput.AlignHCenter
      placeholder: lock.tr("MELLON // PASSCODE")
      color: lock.inputFill
      textColor: lock.sterlingWhite
      mutedColor: lock.mutedStone
      accentColor: lock.moonlightBlue
      errorColor: lock.brightCrimson
      outlineColor: lock.activeInput ? lock.moonlightBlue : lock.carvedStone
      outlineErrorColor: lock.mordorCrimson
    }

    Binding {
      target: field.input
      property: "color"
      value: field.revealed ? lock.sterlingWhite : lock.moonlightBlue
    }

    Text {
      anchors.horizontalCenter: parent.horizontalCenter
      opacity: lock.snapshotMode ? 0 : 0.90
      text: lock.failedAttempts > 0
        ? lock.tr(lock.failedAttempts === 1 ? "CITADEL WARD: 1 FAILED ATTEMPT" : "CITADEL WARD: %1 FAILED ATTEMPTS").arg(lock.failedAttempts)
        : (lock.userName.toUpperCase() + "  •  MINAS TIRITH")
      textFormat: Text.PlainText
      color: lock.failedAttempts > 0 ? lock.brightCrimson : lock.mutedStone
      font.family: lock.monoFont
      font.pixelSize: Math.round(Style.font.baseSize * 0.74)
      font.weight: Font.Medium
      font.letterSpacing: 2.2
    }
  }
}
