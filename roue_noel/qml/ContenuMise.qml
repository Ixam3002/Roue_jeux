import QtQuick
import QtQuick.Controls.Basic

FocusScope {
    id: contenu
    required property var fen
    readonly property int maximum: fen.f.maximum
    property int mise: fen.f.depart
    function poser(m) { mise = Math.max(0, Math.min(maximum, m)) }

    width: parent ? parent.width : 0
    height: colonne.height
    focus: true
    Keys.onReturnPressed: fen.repondre({ mise: mise })
    Keys.onLeftPressed: poser(mise - 10)
    Keys.onRightPressed: poser(mise + 10)
    Keys.onUpPressed: poser(mise + 50)
    Keys.onDownPressed: poser(mise - 50)

    Column {
        id: colonne
        width: parent.width
        spacing: 16 * Theme.u
        Texte {
            property real affichee: contenu.mise
            Behavior on affichee { NumberAnimation { duration: 250 } }
            width: parent.width; text: Math.round(affichee); taille: 86; color: Theme.or; poids: 700
        }
        Slider {
            id: glissiere
            width: parent.width; height: 46 * Theme.u
            from: 0; to: Math.max(1, contenu.maximum); value: contenu.mise; focusPolicy: Qt.NoFocus
            onMoved: contenu.poser(value >= to ? contenu.maximum : Math.round(value / 10) * 10)
            background: Rectangle { y: (parent.height - height) / 2; width: parent.width; height: 16 * Theme.u; radius: height / 2; color: "#40000000"; border { width: 1.5 * Theme.u; color: "#55FFFFFF" }
                Rectangle { width: glissiere.visualPosition * parent.width; height: parent.height; radius: height / 2; color: Theme.or } }
            handle: Rectangle {
                x: glissiere.visualPosition * (glissiere.width - width); y: (glissiere.height - height) / 2
                width: 42 * Theme.u; height: width; radius: 8 * Theme.u; color: Theme.sapin; rotation: glissiere.pressed ? 14 : 0
                border { width: 2 * Theme.u; color: Qt.lighter(Theme.sapin, 1.5) }
                Rectangle { anchors.horizontalCenter: parent.horizontalCenter; width: 8 * Theme.u; height: parent.height; color: Theme.or }
                Rectangle { anchors.verticalCenter: parent.verticalCenter; height: 8 * Theme.u; width: parent.width; color: Theme.or }
            }
        }
        Grid {
            id: grille
            columns: Theme.portrait ? 4 : 7
            spacing: 8 * Theme.u
            Repeater {
                model: contenu.fen.f.deltas.concat([0])
                Bouton {
                    required property int modelData
                    width: (contenu.width - (grille.columns - 1) * grille.spacing) / grille.columns
                    leftPadding: 2; rightPadding: 2; taille: 22
                    text: modelData === 0 ? "Tapis !" : (modelData > 0 ? "+" : "−") + Math.abs(modelData)
                    couleur: modelData === 0 ? "#7E45C4" : modelData > 0 ? Theme.sapin : Theme.rouge
                    enabled: modelData === 0 ? contenu.mise < contenu.maximum : modelData > 0 ? contenu.mise + modelData <= contenu.maximum : contenu.mise + modelData >= 0
                    onClicked: contenu.poser(modelData === 0 ? contenu.maximum : contenu.mise + modelData)
                }
            }
        }
        Row {
            id: actions
            readonly property int n: contenu.fen.f.retour ? 3 : 2
            readonly property real l: (contenu.width - (n - 1) * spacing) / n
            spacing: 12 * Theme.u
            Bouton { width: actions.l; text: "Valider"; onClicked: contenu.fen.repondre({ mise: contenu.mise }) }
            Bouton { visible: contenu.fen.f.retour; width: actions.l; text: "← Retour"; couleur: "#C2600C"; onClicked: contenu.fen.repondre({ retour: true }) }
            Bouton { width: actions.l; text: "Annuler le jeu"; couleur: Theme.gris; onClicked: pont.annuler(contenu.fen.f.numero) }
        }
    }
}
