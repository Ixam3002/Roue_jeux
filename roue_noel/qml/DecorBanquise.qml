import QtQuick
import QtQuick.Shapes

// Manche 2 : la banquise, ses icebergs, ses igloos chauffés et ses pêcheurs.
Item {
    id: decor
    property real sol: 0
    readonly property real u: Theme.u

    Rectangle {     // bras de mer
        y: decor.sol - 70 * decor.u; x: -0.06 * decor.width; width: decor.width * 1.12; height: 130 * decor.u
        gradient: Gradient { GradientStop { position: 0; color: "#1C7FA6" } GradientStop { position: 1; color: "#0B4A6F" } }
    }
    Repeater {      // icebergs qui dérivent
        model: [[0.02, 210, 0], [0.3, 130, 1], [0.5, 190, 2], [0.9, 170, 3]]
        Item {
            id: glace
            required property var modelData
            readonly property real l: modelData[1] * decor.u
            x: modelData[0] * decor.width; y: decor.sol - 30 * decor.u - l * 0.72
            Shape {
                preferredRendererType: Shape.CurveRenderer
                ShapePath { strokeColor: "transparent"; fillColor: "#F2FDFF"; PathPolyline { path: [[0, 0.72], [0.08, 0.36], [0.24, 0.3], [0.4, 0], [0.56, 0.2], [0.68, 0.14], [0.9, 0.46], [1, 0.72]].map(q => Qt.point(q[0] * glace.l, q[1] * glace.l)) } }
                ShapePath { strokeColor: "transparent"; fillColor: "#A9DDEB"; PathPolyline { path: [[0.4, 0], [0.56, 0.2], [0.68, 0.14], [0.9, 0.46], [1, 0.72], [0.62, 0.72], [0.5, 0.42]].map(q => Qt.point(q[0] * glace.l, q[1] * glace.l)) } }
            }
            SequentialAnimation on rotation { loops: Animation.Infinite
                NumberAnimation { to: 2.2; duration: 2600 + glace.modelData[2] * 500; easing.type: Easing.InOutSine }
                NumberAnimation { to: -2.2; duration: 2600 + glace.modelData[2] * 500; easing.type: Easing.InOutSine } }
        }
    }
    Shape {         // bord de la banquise
        preferredRendererType: Shape.CurveRenderer
        ShapePath { strokeColor: "transparent"; fillColor: "#DDF6FB"; PathPolyline { path: [[-0.06, 24], [0.1, 6], [0.2, 26], [0.38, 10], [0.52, 30], [0.7, 8], [0.84, 26], [1.06, 12], [1.06, 400], [-0.06, 400]].map(q => Qt.point(q[0] * decor.width, decor.sol + (q[1] - 12) * decor.u)) } }
    }
    Repeater {      // igloos : un clic fait sortir de la buée
        model: [[0.1, 190, 20], [0.41, 150, 8], [0.76, 205, 22]]
        Item {
            id: igloo
            required property var modelData
            readonly property real k: modelData[1] * decor.u / 200
            x: modelData[0] * decor.width; y: decor.sol + modelData[2] * decor.u - 118 * k
            width: 200 * k; height: 118 * k
            Loader { id: buee; x: 84 * igloo.k; y: 10 * igloo.k; active: !Theme.logiciel; source: "Fumee.qml" }
            Item {
                width: 170 * igloo.k; height: 100 * igloo.k; clip: true
                Rectangle {
                    width: parent.width; height: width; radius: width / 2
                    gradient: Gradient { GradientStop { position: 0; color: "#FFFFFF" } GradientStop { position: 0.6; color: "#B7E3EE" } }
                    border { width: 2 * igloo.k; color: "#8CC8D9" }
                    Repeater { model: 4; Rectangle { required property int index; y: (24 + index * 21) * igloo.k; x: parent.width / 2 - width / 2; width: parent.width * [0.7, 0.88, 0.97, 1][index]; height: 2 * igloo.k; color: "#8CC8D9" } }
                    Repeater { model: 14; Rectangle { required property int index; y: (25 + (index % 4) * 21) * igloo.k; x: (28 + (index * 37) % 112) * igloo.k; width: 2 * igloo.k; height: 20 * igloo.k; color: "#8CC8D9" } }
                }
            }
            Rectangle { x: 112 * igloo.k; y: 46 * igloo.k; width: 78 * igloo.k; height: 60 * igloo.k; radius: 28 * igloo.k; color: "#D3F0F7"; border { width: 2 * igloo.k; color: "#8CC8D9" }
                Rectangle { anchors.centerIn: parent; anchors.verticalCenterOffset: 5 * igloo.k; width: 48 * igloo.k; height: 46 * igloo.k; radius: 22 * igloo.k; color: "#FFC45E"
                    SequentialAnimation on color { loops: Animation.Infinite; ColorAnimation { to: "#FF9D3C"; duration: 900 } ColorAnimation { to: "#FFD27A"; duration: 1300 } } } }
            Texte { x: 78 * igloo.k; y: -14 * igloo.k; text: "★"; color: Theme.or; font.pixelSize: 30 * igloo.k }
            MouseArea { anchors.fill: parent; hoverEnabled: true; onContainsMouseChanged: pont.survoler(containsMouse); onClicked: if (buee.item) buee.item.hoquet() }
        }
    }
    Repeater {      // pingouins qui se dandinent
        model: [[0.27, 62], [0.31, 44], [0.62, 58], [0.66, 40], [0.95, 60]]
        Dessin { required property var modelData; nom: "pingouin"; width: modelData[1] * decor.u; x: modelData[0] * decor.width; y: decor.sol + 24 * decor.u - height }
    }
}
