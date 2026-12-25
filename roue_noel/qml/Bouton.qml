import QtQuick
import QtQuick.Controls.Basic

// Bouton en relief : il s'enfonce au clic et se soulève au survol.
Button {
    id: bouton

    property color couleur: Theme.sapin
    property real taille: 24
    readonly property real relief: 5 * Theme.u

    padding: 12 * Theme.u
    leftPadding: 24 * Theme.u
    rightPadding: leftPadding
    bottomPadding: padding + relief
    scale: hovered && enabled ? 1.04 : 1
    Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }

    onHoveredChanged: pont.survoler(hovered && enabled)
    Component.onDestruction: if (hovered) pont.survoler(false)

    contentItem: Texte {
        text: bouton.text
        taille: bouton.taille
        poids: 600
        color: bouton.enabled ? Theme.encre(bouton.couleur) : "#B9C2D2"
        transform: Translate { y: bouton.down ? bouton.relief : 0 }
    }
    background: Item {
        Rectangle {
            anchors.fill: parent
            anchors.topMargin: bouton.relief
            radius: 18 * Theme.u
            color: Qt.darker(face.base, 1.7)
        }
        Rectangle {
            id: face
            readonly property color base: bouton.enabled ? bouton.couleur : "#4A5568"
            width: parent.width
            height: parent.height - bouton.relief
            y: bouton.down ? bouton.relief : 0
            radius: 18 * Theme.u
            gradient: Gradient {
                GradientStop { position: 0; color: Qt.lighter(face.base, bouton.hovered ? 1.45 : 1.25) }
                GradientStop { position: 1; color: face.base }
            }
            border.width: bouton.visualFocus ? 4 * Theme.u : 1.5 * Theme.u
            border.color: bouton.visualFocus ? Theme.or : Qt.lighter(face.base, 1.6)
        }
    }
}
