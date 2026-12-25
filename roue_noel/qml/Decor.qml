import QtQuick
import QtQuick.Particles

// Ciel, monde 3D de la manche et neige qui tombe. Rien ne suit la souris.
Item {
    id: decor

    property int voulue: 0              // 0 : village, 1 : banquise, 2 : royaume des bonbons
    property int ambiance: 0            // celle qui est affichée (change derrière la tempête)
    readonly property var ciel: [["#0B1533", "#24427D", "#7E9ACB"], ["#04202F", "#12607F", "#8CC9DA"], ["#24123F", "#6E3A80", "#E3A3C1"]][ambiance]
    readonly property alias monde: monde.item

    onVoulueChanged: if (voulue !== ambiance) tempete.restart()

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0; color: decor.ciel[0] }
            GradientStop { position: 0.42; color: decor.ciel[1] }
            GradientStop { position: 0.72; color: decor.ciel[2] }
        }
    }
    Repeater {  // étoiles
        model: 70
        Rectangle {
            id: etoile
            required property int index
            readonly property real a: Math.abs(Math.sin(index * 78.233) * 43758.5) % 1
            readonly property real b: Math.abs(Math.sin(index * 39.425) * 24634.6) % 1
            x: a * decor.width; y: b * b * decor.height * 0.45
            width: (1.5 + (index % 4) * 0.7) * Theme.u; height: width; radius: width / 2
            color: index % 7 ? "#FFFFFF" : "#FFE9A8"
            SequentialAnimation on opacity {
                running: etoile.index % 4 === 0
                loops: Animation.Infinite
                NumberAnimation { to: 0.25; duration: 1500 + etoile.a * 2200 }
                NumberAnimation { to: 1; duration: 1500 + etoile.b * 2200 }
            }
        }
    }
    Loader {
        id: monde
        anchors.fill: parent
        Component.onCompleted: if (!Theme.logiciel) setSource("monde/Monde.qml", { ambiance: Qt.binding(() => decor.ambiance) })
    }
    Loader {    // sans carte graphique : de simples collines
        anchors.fill: parent; active: Theme.logiciel
        sourceComponent: Item {
            Repeater { model: 3; Rectangle { required property int index; width: decor.width * 1.5; height: decor.height * 0.5; radius: height / 2; x: [-0.6, 0.2, -0.25][index] * decor.width; y: decor.height * [0.78, 0.82, 0.88][index]; color: Qt.darker(["#D5E0F2", "#D2E8F2", "#F4D0DE"][decor.ambiance], 1.24 - index * 0.12) } }
        }
    }
    Loader { anchors.fill: parent; active: !Theme.logiciel; sourceComponent: neige }
    Component {
        id: neige
        ParticleSystem {
            ImageParticle { source: "image://noel/bouffee"; color: "#FFFFFF"; alpha: 0.85; entryEffect: ImageParticle.None }
            Emitter {
                width: parent.width * 1.2; x: -parent.width * 0.1; y: -20; height: 1
                startTime: 12000
                emitRate: 18; lifeSpan: 14000; maximumEmitted: 300
                size: 8 * Theme.u; sizeVariation: 6 * Theme.u
                velocity: PointDirection { y: 76 * Theme.u; yVariation: 30 * Theme.u; xVariation: 16 * Theme.u }
            }
        }
    }
    Rectangle { id: blizzard; anchors.fill: parent; color: "white"; opacity: 0; visible: opacity > 0 }
    SequentialAnimation {   // la tempête blanche cache le changement de décor
        id: tempete
        NumberAnimation { target: blizzard; property: "opacity"; to: 1; duration: 700; easing.type: Easing.InQuad }
        ScriptAction { script: decor.ambiance = decor.voulue }
        PauseAnimation { duration: 350 }
        NumberAnimation { target: blizzard; property: "opacity"; to: 0; duration: 1300; easing.type: Easing.OutQuad }
    }
}
