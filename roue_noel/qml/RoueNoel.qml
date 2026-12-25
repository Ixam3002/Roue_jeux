import QtQuick
import QtQuick.Shapes

// La roue, inclinée en perspective ; l'aiguille dorée montre la case.
Item {
    id: roue

    property real px: 0
    property real py: 0
    property bool panne: false          // ampoules dévissées par un lutin farceur
    readonly property bool libre: pont.enPartie && !pont.occupe && !pont.tourne
    readonly property real d: Math.min(width, height)
    readonly property real k: d / 700

    Item {
        id: plateau
        width: roue.d; height: roue.d
        anchors.centerIn: parent
        transform: [
            Rotation { origin.x: plateau.width / 2; origin.y: plateau.height / 2; axis { x: 1; y: 0; z: 0 } angle: 9 - roue.py * 7 },
            Rotation { origin.x: plateau.width / 2; origin.y: plateau.height / 2; axis { x: 0; y: 1; z: 0 } angle: roue.px * 11 }
        ]

        Rectangle { anchors { fill: parent; margins: 14 * roue.k; topMargin: 34 * roue.k; bottomMargin: -6 * roue.k } radius: width / 2; color: "#66000000" }
        Rectangle { anchors { fill: parent; margins: 26 * roue.k } radius: width / 2; color: "#062A1A" }
        Image {         // disque : dans l'image, la roue occupe 840/930 du rayon
            readonly property real diametre: roue.d - 78 * roue.k
            anchors.centerIn: parent
            width: diametre * 930 / 840; height: width
            source: pont.imageRoue
            rotation: -pont.angle
            smooth: true; mipmap: true
        }
        Rectangle {     // reflet
            anchors.centerIn: parent
            width: roue.d - 78 * roue.k; height: width; radius: width / 2
            gradient: Gradient { GradientStop { position: 0; color: "#3DFFFFFF" } GradientStop { position: 0.42; color: "#00FFFFFF" } GradientStop { position: 1; color: "#40000000" } }
            border { width: 4 * roue.k; color: Theme.or }
        }
        Image { anchors.fill: parent; anchors.margins: -10 * roue.k; source: "image://noel/couronne"; mipmap: true }
        Repeater {      // ampoules : elles courent quand la roue tourne
            id: ampoules
            property int pas: 0
            model: 28
            Rectangle {
                id: ampoule
                required property int index
                readonly property real a: index / 28 * Math.PI * 2
                readonly property bool allumee: !roue.panne && (index + ampoules.pas) % (pont.tourne ? 4 : 2) === 0
                width: 17 * roue.k; height: width; radius: width / 2
                x: roue.d / 2 + Math.cos(a) * (roue.d / 2 - 33 * roue.k) - width / 2
                y: roue.d / 2 + Math.sin(a) * (roue.d / 2 - 33 * roue.k) - height / 2
                color: allumee ? ["#FFE066", "#FF5A5A", "#FFFFFF", "#6FFFA0"][index % 4] : "#5A4A2A"
                border { width: 1.5 * roue.k; color: "#80FFFFFF" }
                Rectangle { visible: ampoule.allumee; anchors.centerIn: parent; width: parent.width * 2; height: width; radius: width / 2; color: ampoule.color; opacity: 0.22 }
            }
        }
        Timer { interval: pont.tourne ? 90 : 620; running: roue.visible; repeat: true; onTriggered: ampoules.pas++ }

        Shape {         // l'élan se lit aussi autour du moyeu
            anchors.fill: parent
            visible: pont.elan > 0
            preferredRendererType: Shape.CurveRenderer
            ShapePath {
                strokeColor: pont.couleurElan; strokeWidth: 15 * roue.k; fillColor: "transparent"; capStyle: ShapePath.RoundCap
                PathAngleArc { centerX: roue.d / 2; centerY: roue.d / 2; radiusX: 78 * roue.k; radiusY: radiusX; startAngle: -90; sweepAngle: 360 * pont.elan }
            }
        }
        Rectangle {     // moyeu
            anchors.centerIn: parent
            width: 122 * roue.k; height: width; radius: width / 2
            gradient: Gradient { GradientStop { position: 0; color: "#FFE9A6" } GradientStop { position: 1; color: "#B97E17" } }
            Rectangle {
                anchors.fill: parent; anchors.margins: 11 * roue.k; radius: width / 2; color: Theme.rouge
                Texte { anchors.centerIn: parent; text: "★"; color: Theme.or; font.pixelSize: 62 * roue.k; rotation: -pont.angle * 2 }
            }
            SequentialAnimation on scale {
                running: roue.libre; loops: Animation.Infinite
                NumberAnimation { to: 1.09; duration: 650; easing.type: Easing.InOutSine }
                NumberAnimation { to: 1; duration: 650; easing.type: Easing.InOutSine }
            }
        }
    }

    MouseArea {
        anchors.centerIn: parent
        width: roue.d; height: roue.d
        hoverEnabled: true
        readonly property bool dedans: Math.hypot(mouseX - width / 2, mouseY - height / 2) < width / 2
        onDedansChanged: pont.survoler(dedans && roue.libre)
        onPressed: mouse => { if (dedans) pont.presserRoue(); else mouse.accepted = false }
        onReleased: pont.relacherRoue()
        onCanceled: pont.relacherRoue()
    }

    Dessin {        // pointeur : tressaute à chaque case qui passe
        id: pointeur
        readonly property real pas: 360 / Math.max(1, pont.nbCases)
        readonly property real dans: ((pont.angle % pas) + pas) % pas / pas
        nom: "pointeur"
        width: 128 * roue.k
        x: (roue.width - width) / 2
        y: (roue.height - roue.d) / 2 - 52 * roue.k
        rotation: pont.tourne && pont.elan === 0 ? 15 * Math.pow(1 - dans, 3) : 0
        transformOrigin: Item.Top
        Behavior on rotation { SmoothedAnimation { velocity: 420 } }
    }
}
