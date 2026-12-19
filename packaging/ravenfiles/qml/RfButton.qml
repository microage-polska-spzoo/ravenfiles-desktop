import QtQuick
import QtQuick.Controls

// Nowoczesny przycisk okna zasobnika RavenFiles (pigulka, wariant glowny i drugorzedny).
Button {
    id: control

    property bool primary: false
    property bool dark: false

    hoverEnabled: true
    padding: 0
    implicitHeight: 34
    implicitWidth: Math.max(92, rfLabel.implicitWidth + 32)

    contentItem: Text {
        id: rfLabel
        text: control.text
        font.pixelSize: 13
        font.weight: Font.DemiBold
        elide: Text.ElideRight
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        color: !control.enabled ? "#9ca3af"
               : control.primary ? "#ffffff"
               : (control.dark ? "#e5e7eb" : "#1f2937")
    }

    background: Rectangle {
        radius: height / 2
        color: control.primary
               ? (control.down ? "#1d4ed8" : (control.hovered ? "#1e5fe0" : "#2563eb"))
               : (control.down ? (control.dark ? "#323846" : "#e5e7eb")
                               : (control.hovered ? (control.dark ? "#2b303b" : "#f3f4f6") : "transparent"))
        border.width: control.primary ? 0 : 1
        border.color: control.dark ? "#3b4252" : "#d1d5db"
    }
}
