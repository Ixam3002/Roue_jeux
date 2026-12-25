import QtQuick

Text {
    property real taille: 24
    property int poids: 500
    color: Theme.neige
    textFormat: Text.PlainText
    wrapMode: Text.WordWrap
    horizontalAlignment: Text.AlignHCenter
    verticalAlignment: Text.AlignVCenter
    font { family: Theme.texte; pixelSize: Math.max(9, taille * Theme.u); variableAxes: ({ wght: poids }) }
}
