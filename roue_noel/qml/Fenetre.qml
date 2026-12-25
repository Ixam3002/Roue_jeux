import QtQuick

// Fenêtre posée sur le jeu : elle bascule vers l'avant à l'ouverture.
FocusScope {
    id: fenetre

    required property var f
    readonly property real maxCarte: Math.min(Theme.portrait ? 840 * Theme.u : 880 * Theme.u, width - 24 * Theme.u)

    function repondre(reponse) { pont.repondre(f.numero, reponse) }

    anchors.fill: parent
    focus: true
    Keys.onEscapePressed: pont.annuler(f.numero)

    Rectangle {
        id: voile
        anchors.fill: parent
        color: "#B0050B1C"
        MouseArea { anchors.fill: parent; hoverEnabled: true; preventStealing: true; onWheel: {} }
        NumberAnimation on opacity { from: 0; to: 1; duration: 220 }
    }

    Panneau {
        id: carte
        width: fenetre.maxCarte
        height: colonne.height + 60 * Theme.u
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.max(tete.height + 4 * Theme.u, (parent.height - height + tete.height * 0.5) / 2)
        bord: Theme.or

        transform: Rotation {
            id: bascule
            origin.x: carte.width / 2; origin.y: carte.height
            axis { x: 1; y: 0; z: 0 }
        }
        ParallelAnimation {
            running: true
            NumberAnimation { target: bascule; property: "angle"; from: -75; to: 0; duration: 620; easing.type: Easing.OutBack }
            NumberAnimation { target: carte; property: "scale"; from: 0.6; to: 1; duration: 420; easing.type: Easing.OutCubic }
        }

        Row {
            id: tete
            anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.top; bottomMargin: (nom === "renne" ? -14 : -40) * Theme.u }
            readonly property bool troupeau: fenetre.f.image === "troupeau"
            readonly property string nom: troupeau ? "renne" : (fenetre.f.image ?? "cadeau")
            Repeater {
                model: tete.troupeau ? 3 : 1
                Dessin {
                    nom: tete.nom
                    width: ({ traineau: 330, renne: tete.troupeau ? 150 : 190, pingouin: 125, bonhomme: 120, lapin: 120 }[tete.nom] ?? 160) * Theme.u
                }
            }
        }
        Column {
            id: colonne
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 34 * Theme.u; topMargin: 48 * Theme.u }
            spacing: 18 * Theme.u

            Texte { width: parent.width; text: fenetre.f.titre; font.family: Theme.titre; taille: 46; color: Theme.or }
            Flickable {
                id: defilement
                readonly property real place: fenetre.height - tete.height - contenu.height - 190 * Theme.u
                visible: enonce.text.length > 0
                width: parent.width; height: Math.min(enonce.height, Math.max(60 * Theme.u, place))
                contentHeight: enonce.height; clip: contentHeight > height
                boundsBehavior: Flickable.StopAtBounds
                Texte {
                    id: enonce
                    width: parent.width
                    text: fenetre.f.texte ?? ""
                    taille: text.length > 260 ? 22 : 27
                    lineHeight: 1.08
                }
            }
            Loader {
                id: contenu
                width: parent.width
                focus: true
                Component.onCompleted: setSource(({
                    saisie: "ContenuSaisie", question: "ContenuQuestion", lettre: "ContenuLettres",
                    mise: "ContenuMise", participants: "ContenuParticipants"
                }[fenetre.f.genre] ?? "ContenuBoutons") + ".qml", { fen: fenetre })
            }
        }
    }
}
