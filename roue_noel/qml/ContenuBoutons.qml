import QtQuick

// Une grille de boutons, avec compte à rebours facultatif. Touches 1 à 9 pour choisir.
FocusScope {
    id: contenu

    required property var fen
    property var boutons: fen.f.boutons
    readonly property real delai: (fen.f.delai ?? 0) * 1000
    property real reste: delai
    readonly property int colonnes: {
        const n = boutons.length, long = Math.max(...boutons.map(b => b.libelle.length))
        return n < 3 || Theme.portrait && long > 12 ? Math.min(n, 2) : long > 21 || n === 4 ? 2 : 3
    }

    width: parent ? parent.width : 0
    height: grille.height + (delai > 0 ? 66 * Theme.u : 0)
    focus: true
    Keys.onPressed: e => {
        const n = e.key - Qt.Key_1
        if (n >= 0 && n < boutons.length && boutons.length > 1) { fen.repondre({ bouton: n }); e.accepted = true }
        else if ((e.key === Qt.Key_Return || e.key === Qt.Key_Enter || e.key === Qt.Key_Space) && boutons.length === 1) { fen.repondre({ bouton: 0 }); e.accepted = true }
    }

    NumberAnimation on reste {
        running: contenu.delai > 0
        from: contenu.delai; to: 0; duration: contenu.delai
        onFinished: contenu.fen.repondre({ delai: true })
    }
    Item {      // la mèche se consume
        visible: contenu.delai > 0
        width: parent.width; height: 50 * Theme.u
        Rectangle {
            anchors { left: parent.left; right: secondes.left; rightMargin: 16 * Theme.u; verticalCenter: parent.verticalCenter }
            height: 14 * Theme.u; radius: height / 2; color: "#40000000"
            Rectangle { height: parent.height; radius: height / 2; width: Math.max(height, parent.width * contenu.reste / Math.max(1, contenu.delai)); color: contenu.reste > 5000 ? "#2E9D3A" : contenu.reste > 2500 ? Theme.or : Theme.rouge
                Behavior on color { ColorAnimation { duration: 400 } } }
        }
        Texte { id: secondes; anchors { right: parent.right; verticalCenter: parent.verticalCenter } text: Math.ceil(contenu.reste / 1000); taille: 40; color: Theme.or; poids: 700 }
    }
    Grid {
        id: grille
        anchors.bottom: parent.bottom
        columns: contenu.colonnes
        spacing: 12 * Theme.u
        Repeater {
            model: contenu.boutons
            Bouton {
                required property var modelData
                required property int index
                width: (contenu.width - (contenu.colonnes - 1) * grille.spacing) / contenu.colonnes
                leftPadding: 8 * Theme.u; rightPadding: leftPadding
                text: modelData.libelle; couleur: modelData.couleur
                onClicked: contenu.fen.repondre({ bouton: index })
            }
        }
    }
}
