import QtQuick

// Version sans carte graphique du cadeau du tirage.
Item {
    property real chute: 0
    property real tremble: 0
    property real boum: 0
    Dessin {
        nom: "cadeau"; width: 320 * Theme.u
        anchors.horizontalCenter: parent.horizontalCenter
        y: (parent.height - height) / 2 * parent.chute
        rotation: Math.sin(parent.tremble * 80) * 9 * parent.tremble
        scale: 1 + parent.boum * 3; opacity: 1 - parent.boum; visible: opacity > 0
    }
}
