import QtQuick

// Alphabet : à la souris ou au clavier. Les lettres déjà proposées sont barrées mais restent jouables.
FocusScope {
    id: contenu
    required property var fen
    readonly property int colonnes: 9
    function possible(l) { return fen.f.voyelles || !"AEIOUY".includes(l) }

    width: parent ? parent.width : 0
    height: colonne.height
    focus: true
    Keys.onPressed: e => {
        const l = e.text.toUpperCase()
        if (/^[A-Z]$/.test(l) && possible(l)) { fen.repondre({ lettre: l }); e.accepted = true }
    }
    Column {
        id: colonne
        width: parent.width
        spacing: 16 * Theme.u
        Grid {
            id: grille
            columns: contenu.colonnes
            spacing: 8 * Theme.u
            Repeater {
                model: "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("")
                Bouton {
                    id: touche
                    required property string modelData
                    required property int index
                    readonly property bool deja: contenu.fen.f.proposees.includes(modelData)
                    width: (contenu.width - (contenu.colonnes - 1) * grille.spacing) / contenu.colonnes
                    padding: 9 * Theme.u; leftPadding: 0; rightPadding: 0
                    text: modelData; taille: 32
                    couleur: "AEIOUY".includes(modelData) ? Theme.sapin : Theme.rouge
                    enabled: contenu.possible(modelData)
                    opacity: deja ? 0.4 : 1
                    onClicked: contenu.fen.repondre({ lettre: modelData })
                    Rectangle { visible: touche.deja; anchors.centerIn: parent; width: parent.width * 0.7; height: 4 * Theme.u; rotation: -20; color: "white" }
                }
            }
        }
        Bouton { width: parent.width; text: "Je passe"; couleur: Theme.gris; onClicked: pont.annuler(contenu.fen.f.numero) }
    }
}
