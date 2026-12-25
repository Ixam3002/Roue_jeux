import QtQuick
import QtQuick.Shapes

// Sapin enneigé et guirlande clignotante.
Item {
    id: sapin
    property bool guirlande: true
    property color vert: "#1C7A48"
    readonly property real k: width / 100
    height: width * 1.4

    Rectangle { x: 43 * sapin.k; y: 118 * sapin.k; width: 14 * sapin.k; height: 22 * sapin.k; color: "#5E3A22" }
    Shape {
        preferredRendererType: Shape.CurveRenderer
        width: parent.width; height: parent.height
        component Etage: ShapePath {
            property real haut
            property real bas
            property real demi
            strokeColor: "transparent"
            PathPolyline { path: [Qt.point(50, haut), Qt.point(50 + demi, bas), Qt.point(50, bas - 7), Qt.point(50 - demi, bas)].map(q => Qt.point(q.x * sapin.k, q.y * sapin.k)) }
        }
        Etage { haut: 58; bas: 126; demi: 46; fillColor: Qt.darker(sapin.vert, 1.25) }
        Etage { haut: 34; bas: 92; demi: 37; fillColor: sapin.vert }
        Etage { haut: 10; bas: 58; demi: 27; fillColor: Qt.lighter(sapin.vert, 1.2) }
        Etage { haut: 10; bas: 32; demi: 12; fillColor: "#F4F9FF" }
    }
    Repeater {
        model: sapin.guirlande ? [[42, 46], [59, 50], [33, 78], [51, 74], [68, 82], [22, 112], [41, 108], [60, 110], [79, 114]] : []
        Rectangle {
            required property var modelData
            required property int index
            x: (modelData[0] - 3) * sapin.k; y: (modelData[1] - 3) * sapin.k
            width: 6.5 * sapin.k; height: width; radius: width / 2
            color: ["#FF4D4D", "#FFE066", "#5CE1E6", "#FF9AD5"][index % 4]
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                PauseAnimation { duration: (index * 170) % 700 }
                NumberAnimation { to: 0.25; duration: 420 }
                NumberAnimation { to: 1; duration: 420 }
            }
        }
    }
    Texte { visible: sapin.guirlande; x: 50 * sapin.k - width / 2; y: 12 * sapin.k - height / 2; text: "★"; color: Theme.or; font.pixelSize: 26 * sapin.k }
}
