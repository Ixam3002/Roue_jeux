import QtQuick

// Version sans carte graphique du cadeau du tirage.
Item {
    id: vue
    property real chute: 0
    property real tremble: 0
    property real boum: 0
    Rectangle {
        width: 240 * Theme.u; height: width; radius: 16 * Theme.u; color: Theme.rouge
        anchors.horizontalCenter: parent.horizontalCenter
        y: (parent.height - height) / 2 * vue.chute
        rotation: Math.sin(vue.tremble * 80) * 9 * vue.tremble
        scale: 1 + vue.boum * 3; opacity: 1 - vue.boum; visible: opacity > 0
        Rectangle { anchors.horizontalCenter: parent.horizontalCenter; width: 40 * Theme.u; height: parent.height; color: Theme.or }
        Rectangle { anchors.verticalCenter: parent.verticalCenter; height: 40 * Theme.u; width: parent.width; color: Theme.or }
    }
}
