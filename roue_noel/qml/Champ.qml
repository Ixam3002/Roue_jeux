import QtQuick
import QtQuick.Controls.Basic

TextField {
    id: champ
    padding: 14 * Theme.u
    color: "#3A2310"
    placeholderTextColor: "#9A8A74"
    horizontalAlignment: Text.AlignHCenter
    selectByMouse: true
    Component.onCompleted: pont.habiller(champ, false)
    font { family: Theme.texte; pixelSize: 28 * Theme.u; variableAxes: ({ wght: 500 }) }
    background: Rectangle { radius: 18 * Theme.u; color: "#FFF9EA"; border { width: (champ.activeFocus ? 4 : 2) * Theme.u; color: Theme.or } }
}
