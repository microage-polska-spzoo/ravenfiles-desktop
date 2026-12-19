import QtQuick

// Proste ikony liniowe naglowka okna zasobnika (folder, aplikacje).
Canvas {
    id: root

    property string kind: "folder"
    property color color: "#111827"

    width: 22
    height: 22
    antialiasing: true

    onColorChanged: requestPaint()
    onKindChanged: requestPaint()
    onPaint: {
        const ctx = getContext("2d");
        ctx.reset();
        ctx.strokeStyle = root.color;
        ctx.lineWidth = 1.8;
        ctx.lineJoin = "round";
        ctx.lineCap = "round";
        if (root.kind === "apps") {
            const s = [[3.5, 3.5], [12.5, 3.5], [3.5, 12.5], [12.5, 12.5]];
            for (let i = 0; i < s.length; i++) {
                ctx.beginPath();
                ctx.rect(s[i][0], s[i][1], 6, 6);
                ctx.stroke();
            }
        } else {
            ctx.beginPath();
            ctx.moveTo(2.5, 5.5);
            ctx.lineTo(8.5, 5.5);
            ctx.lineTo(10.5, 8);
            ctx.lineTo(19.5, 8);
            ctx.lineTo(19.5, 17.5);
            ctx.lineTo(2.5, 17.5);
            ctx.closePath();
            ctx.stroke();
        }
    }
}
