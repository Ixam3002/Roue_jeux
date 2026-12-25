import QtQuick

// La réponse apparaît dans la même fenêtre : la carte se retourne.
FocusScope {
    id: contenu
    required property var fen
    property bool revelee: false

    width: parent ? parent.width : 0
    height: colonne.height
    focus: true
    Keys.onReturnPressed: revelee = true
    Keys.onSpacePressed: revelee = true

    Column {
        id: colonne
        width: parent.width
        spacing: 18 * Theme.u
        Rectangle {
            id: carte
            width: parent.width; height: Math.max(92 * Theme.u, reponse.implicitHeight + 34 * Theme.u); radius: 20 * Theme.u
            color: tour.angle < 90 ? Theme.verreClair : "#FFF9EA"
            border { width: 2 * Theme.u; color: Theme.or }
            transform: Rotation { id: tour; origin.x: carte.width / 2; origin.y: carte.height / 2; axis { x: 1; y: 0; z: 0 } angle: contenu.revelee ? 180 : 0
                Behavior on angle { NumberAnimation { duration: 700; easing.type: Easing.InOutBack } } }
            Texte { visible: tour.angle < 90; anchors.centerIn: parent; text: "Réponds à voix haute, puis touche la carte"; color: Theme.brume; taille: 22 }
            Texte {
                id: reponse
                visible: tour.angle >= 90
                width: parent.width - 30 * Theme.u; anchors.centerIn: parent
                text: contenu.fen.f.reponse; color: Theme.rouge; taille: 34; poids: 700
                transform: Scale { origin.y: reponse.height / 2; yScale: -1 }
            }
            TapHandler { onTapped: contenu.revelee = true }
            HoverHandler { enabled: !contenu.revelee; onHoveredChanged: pont.survoler(hovered) }
        }
        Bouton { visible: !contenu.revelee; width: parent.width; text: "Voir la réponse"; onClicked: contenu.revelee = true }
        Row {
            visible: contenu.revelee
            spacing: 12 * Theme.u
            Repeater {
                model: contenu.fen.f.boutons
                Bouton { required property var modelData; required property int index
                    width: (contenu.width - 12 * Theme.u) / 2; text: modelData.libelle; couleur: modelData.couleur; onClicked: contenu.fen.repondre({ bouton: index }) }
            }
        }
    }
}
