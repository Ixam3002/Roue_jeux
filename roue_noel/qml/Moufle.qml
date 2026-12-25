import QtQuick

// À poser dans un élément cliquable : la moufle s'affiche au-dessus tant que `active` est vrai.
// Qt gère lui-même le survol : le curseur ne peut plus rester coincé.
Item {
    id: moufle
    property bool active: true
    anchors.fill: parent
    onActiveChanged: pont.habiller(moufle, active)
    Component.onCompleted: pont.habiller(moufle, active)
}
