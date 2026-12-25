import QtQuick

// Inscription des joueurs : chaque prénom devient un cadeau.
FocusScope {
    id: accueil
    required property var f
    property var noms: []
    readonly property var couleurs: ["#C8172F", "#2563C9", "#1B7F47", "#7E45C4", "#EE7A14", "#0F9AA0", "#E2508F", "#D9A213", "#3D51A8", "#69A82A"]

    function ajouter() {
        const nom = champ.text.trim()
        const connu = noms.some(n => n.toLowerCase() === nom.toLowerCase())
        if (!nom) return
        if (connu || noms.length >= f.maximum) { refus.restart(); return }
        noms = noms.concat([nom])
        champ.clear()
    }
    function commencer() { ajouter(); pont.repondre(f.numero, { noms: noms }) }

    anchors.fill: parent
    focus: true
    Keys.onEscapePressed: pont.annuler(f.numero)
    MouseArea { anchors.fill: parent; z: -1; onClicked: champ.forceActiveFocus(); enabled: false }

    Texte {
        id: grandTitre
        anchors.horizontalCenter: parent.horizontalCenter
        y: 52 * Theme.u
        text: "La roue de Noël"; font.family: Theme.titre; taille: 108; color: "white"
        style: Text.Raised; styleColor: Theme.rouge
        transform: Rotation { id: balance; origin.x: grandTitre.width / 2; origin.y: 0; axis { x: 1; y: 0; z: 0 } }
        SequentialAnimation { running: true; loops: Animation.Infinite
            NumberAnimation { target: balance; property: "angle"; from: -16; to: 16; duration: 2400; easing.type: Easing.InOutSine }
            NumberAnimation { target: balance; property: "angle"; from: 16; to: -16; duration: 2400; easing.type: Easing.InOutSine } }
    }
    Dessin { id: attelage; nom: "traineau"; width: 340 * Theme.u; anchors.horizontalCenter: parent.horizontalCenter; y: carte.y - height + 26 * Theme.u; z: 2 }

    Panneau {
        id: carte
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.max(grandTitre.y + grandTitre.height + 92 * Theme.u, (parent.height - height) * 0.62)
        width: Math.min(820 * Theme.u, parent.width - 24 * Theme.u)
        height: colonne.height + 70 * Theme.u
        bord: Theme.or
        Column {
            id: colonne
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 34 * Theme.u; topMargin: 40 * Theme.u }
            spacing: 20 * Theme.u
            Texte { width: parent.width; text: accueil.f.titre; font.family: Theme.titre; taille: 50; color: Theme.or }
            Row {
                id: saisie
                width: parent.width; spacing: 12 * Theme.u
                Champ { id: champ; objectName: "champPrenom"; focus: true; width: parent.width - plus.width - 12 * Theme.u; maximumLength: 14; horizontalAlignment: Text.AlignLeft; placeholderText: accueil.noms.length < accueil.f.maximum ? "Ton prénom, puis Entrée" : "La hotte est pleine !"; onAccepted: text.trim() ? accueil.ajouter() : accueil.noms.length ? accueil.commencer() : undefined }
                Bouton { id: plus; text: "Ajouter"; enabled: champ.text.trim().length > 0; focusPolicy: Qt.NoFocus; onClicked: accueil.ajouter() }
                SequentialAnimation { id: refus
                    loops: 3
                    NumberAnimation { target: champ; property: "rotation"; to: 2; duration: 50 }
                    NumberAnimation { target: champ; property: "rotation"; to: -2; duration: 50 }
                    NumberAnimation { target: champ; property: "rotation"; to: 0; duration: 40 } }
            }
            Texte { visible: accueil.noms.length === 0; width: parent.width; height: 90 * Theme.u; text: "Les lutins attendent les prénoms…\n(sans prénom, deux joueurs mystère prendront place)"; taille: 21; color: Theme.brume }
            Flow {
                visible: accueil.noms.length > 0
                width: parent.width; spacing: 10 * Theme.u
                Repeater {
                    model: accueil.noms.length
                    Rectangle {
                        id: puce
                        required property int index
                        color: accueil.couleurs[index % 10]
                        width: rangee.width + 28 * Theme.u; height: 52 * Theme.u; radius: height / 2
                        border { width: 2 * Theme.u; color: "#80FFFFFF" }
                        Row {
                            id: rangee
                            anchors.centerIn: parent; spacing: 10 * Theme.u
                            Texte { text: accueil.noms[puce.index] ?? ""; wrapMode: Text.NoWrap; taille: 24; color: Theme.encre(puce.color); anchors.verticalCenter: parent.verticalCenter }
                            Texte { text: "✕"; taille: 20; color: Theme.encre(puce.color); anchors.verticalCenter: parent.verticalCenter }
                        }
                        MouseArea { anchors.fill: parent; hoverEnabled: true; onContainsMouseChanged: pont.survoler(containsMouse); Component.onDestruction: if (containsMouse) pont.survoler(false)
                            onClicked: accueil.noms = accueil.noms.filter((n, i) => i !== puce.index) }
                        NumberAnimation on scale { from: 0; to: 1; duration: 500; easing.type: Easing.OutBack }
                        NumberAnimation on rotation { from: -30; to: 0; duration: 600; easing.type: Easing.OutElastic }
                    }
                }
            }
            Bouton { width: parent.width; text: accueil.noms.length ? "C'est parti ! (" + accueil.noms.length + (accueil.noms.length > 1 ? " joueurs)" : " joueur)") : "Commencer"; couleur: Theme.rouge; taille: 28; onClicked: accueil.commencer() }
        }
    }
}
