import QtQuick
import QtQuick.Particles
import QtQuick.Shapes

// Paysage en plusieurs plans : chacun glisse à sa vitesse quand la souris bouge (profondeur).
Item {
    id: decor

    property real px: 0                 // position de la souris, de -1 à 1
    property real py: 0
    property int voulue: 0              // 0 : village, 1 : banquise, 2 : royaume des bonbons
    property int ambiance: 0            // celle qui est affichée (change derrière la tempête)
    readonly property var palettes: [
        { ciel: ["#060D24", "#16306A", "#3C5FA3", "#8FB2DE"], mont: "#33538F", cime: "#DCE8FA", colline: "#7E9FD0", bord: "#C9DCF5", bas: "#B7CEEE" },
        { ciel: ["#021A2E", "#0A4C6E", "#2F93B0", "#BDEBF2"], mont: "#2C7E9E", cime: "#E4FAFF", colline: "#7CC9DC", bord: "#BDEBF5", bas: "#8FD3E6" },
        { ciel: ["#1E0B38", "#5B2478", "#C65A9B", "#FFC9B8"], mont: "#8B4A8F", cime: "#FFE3F0", colline: "#E793BE", bord: "#FFD6E6", bas: "#F9B4D0" }
    ]
    readonly property var pal: palettes[ambiance]
    readonly property real u: Theme.u

    onVoulueChanged: if (voulue !== ambiance) tempete.restart()
    readonly property real sol: height * (Theme.portrait ? 0.93 : 0.91)

    function relief(points, base) {     // courbe lissée qui se referme en bas
        const l = width * 1.12, x0 = -width * 0.06
        let d = "M " + x0 + " " + (height + 60)
        points.forEach((h, i) => {
            const x = x0 + l * i / (points.length - 1), y = base - h * u
            if (i === 0) { d += " L " + x + " " + y; return }
            const xp = x0 + l * (i - 1) / (points.length - 1), yp = base - points[i - 1] * u, m = (x + xp) / 2
            d += " C " + m + " " + yp + " " + m + " " + y + " " + x + " " + y
        })
        return d + " L " + (x0 + l) + " " + (height + 60) + " Z"
    }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0; color: decor.pal.ciel[0] }
            GradientStop { position: 0.45; color: decor.pal.ciel[1] }
            GradientStop { position: 0.72; color: decor.pal.ciel[2] }
            GradientStop { position: 1; color: decor.pal.ciel[3] }
        }
    }

    Item {      // étoiles
        x: -decor.px * 6 * decor.u; y: -decor.py * 4 * decor.u
        width: parent.width; height: parent.height * 0.6
        Repeater {
            model: 80
            Rectangle {
                id: etoile
                required property int index
                readonly property real a: Math.abs(Math.sin(index * 78.233) * 43758.5) % 1
                readonly property real b: Math.abs(Math.sin(index * 39.425) * 24634.6) % 1
                x: a * decor.width; y: b * b * parent.height
                width: (1.5 + (index % 5) * 0.7) * decor.u; height: width; radius: width / 2
                color: index % 7 ? "#FFFFFF" : "#FFE9A8"
                SequentialAnimation on opacity {
                    running: etoile.index % 3 === 0
                    loops: Animation.Infinite
                    NumberAnimation { to: 0.2; duration: 900 + etoile.a * 2200 }
                    NumberAnimation { to: 1; duration: 900 + etoile.b * 2200 }
                }
            }
        }
    }

    Repeater {  // aurore boréale, discrète
        model: [["#0032F0A0", "#3A32F0A0"]]
        Shape {
            id: voile
            required property var modelData
            required property int index
            property real vague: 0
            width: decor.width; height: decor.height * 0.5
            x: -decor.px * 10 * decor.u
            NumberAnimation on vague { from: 0; to: Math.PI * 2; duration: 17000 + voile.index * 5000; loops: Animation.Infinite }
            ShapePath {
                strokeColor: "transparent"
                fillGradient: LinearGradient {
                    y1: 0; y2: voile.height * 0.75
                    GradientStop { position: 0; color: voile.modelData[0] }
                    GradientStop { position: 0.65; color: voile.modelData[1] }
                    GradientStop { position: 1; color: voile.modelData[0] }
                }
                PathPolyline {
                    path: {
                        const haut = [], bas = [], n = 26
                        for (let i = 0; i <= n; i++) {
                            const t = i / n, x = (0.08 + voile.index * 0.2 + t * 0.55) * voile.width
                            const o = Math.sin(t * 7 + voile.vague + voile.index) * 26 + Math.sin(t * 13 - voile.vague * 2) * 9
                            const bord = Math.sin(t * Math.PI)
                            haut.push(Qt.point(x + 40 * decor.u, (60 + o) * decor.u))
                            bas.unshift(Qt.point(x, (60 + o + 250 * bord) * decor.u))
                        }
                        return haut.concat(bas)
                    }
                }
            }
        }
    }

    Shape {     // montagnes
        x: -decor.px * 12 * decor.u
        preferredRendererType: Shape.CurveRenderer
        ShapePath { strokeColor: "transparent"; fillColor: decor.pal.mont
            PathPolyline { path: [[-0.1, 1.2], [-0.1, 0.62], [0.06, 0.44], [0.17, 0.6], [0.3, 0.47], [0.43, 0.62], [0.55, 0.42], [0.68, 0.58], [0.82, 0.4], [0.96, 0.57], [1.1, 0.46], [1.1, 1.2]].map(q => Qt.point(q[0] * decor.width, q[1] * decor.height)) } }
    }
    Repeater {  // sommets enneigés
        model: [[0.06, 0.44], [0.3, 0.47], [0.55, 0.42], [0.82, 0.4]]
        Shape {
            required property var modelData
            x: modelData[0] * decor.width - decor.px * 12 * decor.u; y: modelData[1] * decor.height
            preferredRendererType: Shape.CurveRenderer
            ShapePath { strokeColor: "transparent"; fillColor: decor.pal.cime
                PathPolyline { path: [[0, 0], [38, 48], [22, 42], [8, 58], [-8, 44], [-22, 56], [-34, 44]].map(q => Qt.point(q[0] * decor.u, q[1] * decor.u)) } }
        }
    }

    Shape {     // collines du fond
        x: -decor.px * 20 * decor.u
        preferredRendererType: Shape.CurveRenderer
        ShapePath { strokeColor: "transparent"; fillColor: decor.pal.colline; PathSvg { path: decor.relief([70, 120, 60, 130, 90, 140, 70, 110], decor.sol) } }
    }

    Loader {    // le plan habité change à chaque manche
        id: habitants
        x: -decor.px * 30 * decor.u; y: -decor.py * 5 * decor.u
        width: parent.width; height: parent.height
        Component.onCompleted: charger()
        function charger() { setSource(["DecorVillage", "DecorBanquise", "DecorBonbons"][decor.ambiance] + ".qml", { sol: Qt.binding(() => decor.sol) }) }
    }

    Shape {     // neige du premier plan
        x: -decor.px * 42 * decor.u
        preferredRendererType: Shape.CurveRenderer
        ShapePath { strokeColor: "transparent"; fillColor: decor.pal.bord; PathSvg { path: decor.relief([6, 26, 2, 30, 8, 24, 4, 20], decor.sol + 16 * decor.u) } }
        ShapePath { strokeColor: "transparent"
            fillGradient: LinearGradient { y1: decor.sol; y2: decor.height; GradientStop { position: 0; color: "#FFFFFF" } GradientStop { position: 1; color: decor.pal.bas } }
            PathSvg { path: decor.relief([0, 14, 34, 6, 26, 0, 18, 6], decor.sol + 52 * decor.u) } }
    }
    Repeater {
        model: decor.ambiance === 0 ? [[0.005, 150], [0.93, 165]] : []
        Sapin {
            required property var modelData
            width: modelData[1] * decor.u
            x: modelData[0] * decor.width - decor.px * 42 * decor.u
            y: decor.height - height - 22 * decor.u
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
                emitRate: 24; lifeSpan: 14000; maximumEmitted: 520
                size: 8 * Theme.u; sizeVariation: 7 * Theme.u
                velocity: PointDirection { y: 82 * Theme.u; yVariation: 34 * Theme.u; xVariation: 16 * Theme.u }
            }
            Wander { anchors.fill: parent; xVariance: 60 * Theme.u; pace: 60 * Theme.u }
        }
    }

    Rectangle {     // la tempête blanche cache le changement de décor
        id: blizzard
        anchors.fill: parent; color: "white"; opacity: 0; visible: opacity > 0
    }
    SequentialAnimation {
        id: tempete
        NumberAnimation { target: blizzard; property: "opacity"; to: 1; duration: 700; easing.type: Easing.InQuad }
        ScriptAction { script: { decor.ambiance = decor.voulue; habitants.charger() } }
        PauseAnimation { duration: 250 }
        NumberAnimation { target: blizzard; property: "opacity"; to: 0; duration: 1300; easing.type: Easing.OutQuad }
    }
}
