import QtQuick

// Okragly awatar z inicjalami (gdy serwer nie ma zdjecia profilowego).
Rectangle {
    id: root

    property string name: ""

    readonly property string initials: {
        const parts = name.split(/[\s._@-]+/).filter(p => p.length > 0);
        if (parts.length === 0) return "?";
        if (parts.length === 1) return parts[0].substring(0, 2).toUpperCase();
        return (parts[0][0] + parts[1][0]).toUpperCase();
    }

    radius: width / 2
    gradient: Gradient {
        GradientStop { position: 0.0; color: "#3b82f6" }
        GradientStop { position: 1.0; color: "#1d4ed8" }
    }

    Text {
        anchors.centerIn: parent
        text: root.initials
        color: "#ffffff"
        font.pixelSize: Math.round(root.width * 0.38)
        font.weight: Font.DemiBold
    }
}
