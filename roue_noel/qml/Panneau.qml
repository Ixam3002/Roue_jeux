import QtQuick
import QtQuick.Effects
import QtQuick.Shapes

// Panneau de verre givré, avec un peu de neige posée dessus.
Item {
    id: panneau

    property bool neige: true
    property color bord: Theme.or
    property color teinte: "#8A1027"    // velours rouge par défaut
    property bool sucre: true           // liseré rayé façon sucre d'orge
    default property alias contenu: interieur.data

    RectangularShadow {
        anchors.fill: fond
        visible: !Theme.logiciel
        radius: fond.radius
        blur: 40 * Theme.u
        color: "#90000000"
        offset.y: 12 * Theme.u
    }
    Rectangle {
        id: fond
        anchors.fill: parent
        radius: 28 * Theme.u
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.alpha(Qt.lighter(panneau.teinte, 1.25), 0.9) }
            GradientStop { position: 0.5; color: Qt.alpha(panneau.teinte, 0.88) }
            GradientStop { position: 1; color: Qt.alpha(Qt.darker(panneau.teinte, 1.9), 0.93) }
        }
        border { width: 2 * Theme.u; color: panneau.bord }
    }
    Shape {
        anchors.fill: parent
        visible: panneau.sucre
        preferredRendererType: Shape.CurveRenderer
        component Liseret: ShapePath {
            fillColor: "transparent"; strokeWidth: 8 * Theme.u
            PathRectangle { width: panneau.width; height: panneau.height; radius: fond.radius }
        }
        Liseret { strokeColor: "#FFF8F0" }
        Liseret { strokeColor: "#E0182F"; capStyle: ShapePath.FlatCap; strokeStyle: ShapePath.DashLine; dashPattern: [2.2, 2.2] }
    }

    Repeater {      // la neige : quelques bosses blanches sur le bord supérieur
        model: panneau.neige ? Math.max(0, Math.floor(panneau.width / (34 * Theme.u)) - 1) : 0
        Rectangle {
            required property int index
            readonly property real alea: Math.abs(Math.sin(index * 12.9898) * 43758.5453) % 1
            width: (46 + alea * 30) * Theme.u
            height: (20 + alea * 13) * Theme.u
            radius: height / 2
            x: Math.min((12 + index * 34 - alea * 6) * Theme.u, panneau.width - width - 8 * Theme.u)
            y: -height * 0.66 + (index === 0 ? 5 * Theme.u : 0)
            color: "#F6FAFF"
        }
    }
    Item { id: interieur; anchors.fill: parent }     // après la neige : les personnages restent devant
}
