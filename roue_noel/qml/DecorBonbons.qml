import QtQuick
import QtQuick.Shapes

// Manche 3 : le royaume des bonbons.
Item {
    id: decor
    property real sol: 0
    readonly property real u: Theme.u

    Repeater {      // sucettes géantes qui tournent
        model: [[0.03, 120, 230, "#FF6FA5"], [0.24, 92, 190, "#5CC8E8"], [0.37, 116, 250, "#8BD36B"], [0.54, 88, 180, "#FFB03A"], [0.68, 124, 240, "#B98BE8"], [0.93, 108, 215, "#FF6FA5"]]
        Item {
            id: sucette
            required property var modelData
            required property int index
            readonly property real d: modelData[1] * decor.u
            x: modelData[0] * decor.width; y: decor.sol - modelData[2] * decor.u + 30 * decor.u
            width: d; height: modelData[2] * decor.u
            Rectangle { anchors.horizontalCenter: parent.horizontalCenter; y: sucette.d * 0.8; width: 11 * decor.u; height: parent.height - y; radius: width / 2; color: "#FFF5EA" }
            Item {
                width: sucette.d; height: width
                RotationAnimator on rotation { from: 0; to: sucette.index % 2 ? 360 : -360; duration: 16000 + sucette.index * 3000; loops: Animation.Infinite }
                Rectangle { anchors.fill: parent; radius: width / 2; color: "#FFFFFF"; border { width: 4 * decor.u; color: sucette.modelData[3] } }
                Shape {
                    anchors.fill: parent; preferredRendererType: Shape.CurveRenderer
                    ShapePath {
                        strokeColor: sucette.modelData[3]; strokeWidth: sucette.d * 0.085; fillColor: "transparent"; capStyle: ShapePath.RoundCap
                        PathPolyline { path: { const l = []; for (let i = 0; i <= 70; i++) { const a = i * 0.26, r = sucette.d * 0.43 * i / 70; l.push(Qt.point(sucette.d / 2 + r * Math.cos(a), sucette.d / 2 + r * Math.sin(a))) } return l } }
                    }
                }
            }
        }
    }
    Repeater {      // maisons en pain d'épice
        model: [[0.1, 140, 12], [0.44, 122, 4], [0.77, 146, 14]]
        Maison { required property var modelData; required property int index; graine: index; mur: "#B5692E"
            width: modelData[1] * decor.u; x: modelData[0] * decor.width; y: decor.sol - height + modelData[2] * decor.u }
    }
    Repeater {      // sucres d'orge plantés dans le glaçage
        model: [0.005, 0.2, 0.335, 0.6, 0.655, 0.885]
        Item {
            id: canne
            required property real modelData
            required property int index
            readonly property real k: (0.8 + index % 3 * 0.22) * decor.u
            x: modelData * decor.width; y: decor.sol - 122 * k + 26 * decor.u
            rotation: index % 2 ? 7 : -6
            Shape {
                preferredRendererType: Shape.CurveRenderer
                component Trace: ShapePath { fillColor: "transparent"; strokeWidth: 18 * canne.k
                    startX: 12 * canne.k; startY: 150 * canne.k
                    PathLine { x: 12 * canne.k; y: 36 * canne.k }
                    PathArc { x: 62 * canne.k; y: 36 * canne.k; radiusX: 25 * canne.k; radiusY: 25 * canne.k }
                    PathLine { x: 62 * canne.k; y: 48 * canne.k } }
                Trace { strokeColor: "#FFFFFF"; capStyle: ShapePath.RoundCap }
                Trace { strokeColor: "#D5122E"; capStyle: ShapePath.FlatCap; strokeStyle: ShapePath.DashLine; dashPattern: [0.75, 0.75] }
            }
        }
    }
    Repeater {      // boules de gomme
        model: 16
        Rectangle { required property int index
            width: (26 + (index * 7) % 24) * decor.u; height: width; radius: width / 2
            x: (index / 16 + 0.018 * (index % 3)) * decor.width; y: decor.sol + (6 + (index * 13) % 26) * decor.u - height * 0.5
            gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(["#FF6FA5", "#5CC8E8", "#8BD36B", "#FFB03A", "#B98BE8"][index % 5], 1.4) } GradientStop { position: 1; color: ["#FF6FA5", "#5CC8E8", "#8BD36B", "#FFB03A", "#B98BE8"][index % 5] } } }
    }
}
