import QtQuick

FocusScope {
    id: contenu
    required property var fen
    width: parent ? parent.width : 0
    height: colonne.height
    focus: true
    Column {
        id: colonne
        width: parent.width
        spacing: 18 * Theme.u
        Champ { id: champ; objectName: "champSaisie"; width: parent.width; focus: true; onAccepted: contenu.fen.repondre({ bouton: 0, texte: text }) }
        Row {
            spacing: 12 * Theme.u
            Repeater {
                model: contenu.fen.f.boutons
                Bouton { required property var modelData; required property int index
                    width: (contenu.width - 12 * Theme.u) / 2; text: modelData.libelle; couleur: modelData.couleur; onClicked: contenu.fen.repondre({ bouton: index, texte: champ.text }) }
            }
        }
    }
}
