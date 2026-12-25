import QtQuick

FocusScope {
    id: contenu
    required property var fen
    readonly property var joueurs: fen.f.joueurs
    property var choisis: joueurs.map((j, i) => i).filter(i => joueurs[i].possible)
    function basculer(i) { choisis = choisis.includes(i) ? choisis.filter(c => c !== i) : choisis.concat([i]) }
    function lancer() { if (choisis.length) fen.repondre({ choisis: choisis }) }

    width: parent ? parent.width : 0
    height: colonne.height
    focus: true
    Keys.onReturnPressed: lancer()
    Column {
        id: colonne
        width: parent.width
        spacing: 18 * Theme.u
        Grid {
            id: grille
            columns: Theme.portrait ? 2 : 3
            spacing: 10 * Theme.u
            Repeater {
                model: contenu.joueurs
                Bouton {
                    required property var modelData
                    required property int index
                    readonly property bool coche: contenu.choisis.includes(index)
                    width: (contenu.width - (grille.columns - 1) * grille.spacing) / grille.columns
                    text: (coche ? "✔ " : "") + modelData.nom
                    couleur: coche ? modelData.couleur : "#3A465E"
                    enabled: modelData.possible
                    onClicked: contenu.basculer(index)
                }
            }
        }
        Row {
            spacing: 12 * Theme.u
            Bouton { width: (contenu.width - 12 * Theme.u) / 2; text: "Lancer le jeu (" + contenu.choisis.length + ")"; enabled: contenu.choisis.length > 0; onClicked: contenu.lancer() }
            Bouton { width: (contenu.width - 12 * Theme.u) / 2; text: "Annuler"; couleur: Theme.gris; onClicked: pont.annuler(contenu.fen.f.numero) }
        }
    }
}
