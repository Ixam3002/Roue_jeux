import QtQuick
import QtQuick.Shapes

// Maisonnette : fenêtres qui vacillent, cheminée qui fume, et un lutin caché dedans.
Item {
    id: maison

    property color mur: "#A8432F"
    property int graine: 0
    readonly property real k: width / 170

    height: width

    // le lutin sort de la cheminée
    Dessin {
        id: lutin
        property real sortie: 0
        nom: "lutin_coucou"
        width: 56 * maison.k
        x: 104 * maison.k
        y: (34 - 52 * sortie) * maison.k
        visible: sortie > 0
        SequentialAnimation {
            id: coucou
            NumberAnimation { target: lutin; property: "sortie"; to: 1; duration: 420; easing.type: Easing.OutBack }
            PauseAnimation { duration: 2200 }
            NumberAnimation { target: lutin; property: "sortie"; to: 0; duration: 260; easing.type: Easing.InQuad }
        }
    }

    Loader {
        id: fumee
        x: 130 * maison.k
        y: 26 * maison.k
        active: !Theme.logiciel
        source: "Fumee.qml"
    }
    Rectangle {     // cheminée
        x: 118 * maison.k; y: 28 * maison.k; width: 28 * maison.k; height: 54 * maison.k; color: "#7A3426"
        Rectangle { x: -4 * maison.k; width: parent.width + 8 * maison.k; height: 9 * maison.k; radius: 4 * maison.k; color: "#F4F9FF" }
    }
    Rectangle {
        x: 26 * maison.k; y: 82 * maison.k; width: 118 * maison.k; height: 88 * maison.k
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.lighter(maison.mur, 1.15) }
            GradientStop { position: 1; color: Qt.darker(maison.mur, 1.25) }
        }
    }
    Shape {         // toit enneigé
        width: 170 * maison.k; height: 100 * maison.k
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: "transparent"; fillColor: "#4A2B24"
            PathPolyline { path: [Qt.point(6, 94), Qt.point(85, 26), Qt.point(164, 94)].map(q => Qt.point(q.x * maison.k, q.y * maison.k)) }
        }
        ShapePath {
            strokeColor: "transparent"; fillColor: "#F4F9FF"
            PathSvg { path: ["M", 2, 90, "L", 80, 20, "Q", 85, 15, 90, 20, "L", 168, 90, "Q", 160, 100, 150, 88, "Q", 140, 96, 130, 78, "Q", 118, 82, 108, 62, "Q", 96, 66, 85, 48, "Q", 74, 68, 62, 62, "Q", 54, 84, 42, 76, "Q", 32, 98, 22, 86, "Q", 12, 100, 2, 90, "Z"].map(v => typeof v === "number" ? v * maison.k : v).join(" ") }
        }
    }
    Rectangle {     // porte et couronne
        x: 72 * maison.k; y: 126 * maison.k; width: 28 * maison.k; height: 44 * maison.k; radius: 5 * maison.k; color: "#1B5B38"
        Rectangle { anchors.horizontalCenter: parent.horizontalCenter; y: 8 * maison.k; width: 15 * maison.k; height: width; radius: width / 2; color: "transparent"; border { width: 4 * maison.k; color: "#C8172F" } }
    }
    Repeater {
        model: [36, 110]
        Rectangle {
            id: vitre
            required property int modelData
            required property int index
            x: modelData * maison.k; y: 98 * maison.k; width: 26 * maison.k; height: 28 * maison.k
            radius: 3 * maison.k
            color: "#FFD875"
            border { width: 3 * maison.k; color: "#5B2F22" }
            Rectangle { anchors.centerIn: parent; width: 2.5 * maison.k; height: parent.height; color: "#5B2F22" }
            Rectangle { anchors.centerIn: parent; height: 2.5 * maison.k; width: parent.width; color: "#5B2F22" }
            SequentialAnimation on color {
                loops: Animation.Infinite
                ColorAnimation { to: "#FFB84A"; duration: 1300 + 370 * vitre.index + 210 * maison.graine }
                ColorAnimation { to: "#FFE49A"; duration: 900 + 290 * maison.graine }
            }
        }
    }
    MouseArea {     // la maison tousse et crache un lutin
        anchors.fill: parent
        hoverEnabled: true
        onContainsMouseChanged: pont.survoler(containsMouse)
        onClicked: {
            if (fumee.status === Loader.Ready) fumee.item.hoquet()
            toux.restart()
            coucou.restart()
        }
    }
    transform: Scale { id: etirement; origin.x: maison.width / 2; origin.y: maison.height }
    SequentialAnimation {
        id: toux
        NumberAnimation { target: etirement; property: "yScale"; to: 0.86; duration: 110 }
        NumberAnimation { target: etirement; property: "yScale"; to: 1; duration: 700; easing.type: Easing.OutElastic }
    }
}
