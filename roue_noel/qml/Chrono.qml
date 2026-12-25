import QtQuick
import QtQuick.Shapes

// Compte à rebours en anneau ; il palpite dans les cinq dernières secondes.
Item {
    id: chrono
    property real restant: 0
    property real duree: 1
    property bool actif: false
    readonly property color teinte: restant > duree * 0.5 ? "#4CC96B" : restant > duree * 0.25 ? Theme.or : "#FF4D4D"
    property real part: restant / Math.max(1, duree)
    Behavior on part { NumberAnimation { duration: 950 } }

    width: 140 * Theme.u; height: width
    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        ShapePath { strokeColor: "#33FFFFFF"; strokeWidth: 12 * Theme.u; fillColor: "#55000000"
            PathAngleArc { centerX: chrono.width / 2; centerY: chrono.height / 2; radiusX: chrono.width / 2 - 8 * Theme.u; radiusY: radiusX; startAngle: 0; sweepAngle: 360 } }
        ShapePath { strokeColor: chrono.teinte; strokeWidth: 12 * Theme.u; fillColor: "transparent"; capStyle: ShapePath.RoundCap
            PathAngleArc { centerX: chrono.width / 2; centerY: chrono.height / 2; radiusX: chrono.width / 2 - 8 * Theme.u; radiusY: radiusX; startAngle: -90; sweepAngle: -360 * chrono.part } }
    }
    Texte { anchors.centerIn: parent; text: chrono.restant; taille: 60; color: chrono.teinte; poids: 700 }
    onRestantChanged: if (actif && restant <= 5 && restant > 0) palpite.restart()
    SequentialAnimation { id: palpite
        NumberAnimation { target: chrono; property: "scale"; to: 1.18; duration: 120 }
        NumberAnimation { target: chrono; property: "scale"; to: 1; duration: 450; easing.type: Easing.OutElastic } }
}
