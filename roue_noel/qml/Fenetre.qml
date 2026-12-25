import QtQuick

// Fenêtre posée sur le jeu : elle bascule vers l'avant à l'ouverture.
FocusScope {
    id: fenetre

    required property var f
    property rect zoneEnigme                // place du panneau de l'énigme à l'écran
    readonly property bool aCote: (f.enigme ?? false) && zoneEnigme.width > 0
    readonly property bool gauche: aCote && !Theme.portrait     // à gauche de l'énigme ; en portrait, au-dessus
    readonly property real largeurLibre: gauche ? zoneEnigme.x : width
    readonly property real basLibre: aCote && Theme.portrait ? zoneEnigme.y - 24 * Theme.u : height
    readonly property real maxCarte: Math.min(880 * Theme.u, largeurLibre - 44 * Theme.u)

    function repondre(reponse) { pont.repondre(f.numero, reponse) }

    anchors.fill: parent
    focus: true
    Keys.onEscapePressed: pont.annuler(f.numero)

    Item {              // voile sombre, percé à l'endroit de l'énigme
        id: voile
        anchors.fill: parent
        readonly property rect trou: fenetre.aCote ? fenetre.zoneEnigme : Qt.rect(0, 0, 0, 0)
        component Ombre: Rectangle { color: "#B0050B1C" }
        Ombre { width: parent.width; height: voile.trou.y }
        Ombre { y: voile.trou.y; width: voile.trou.x; height: voile.trou.height }
        Ombre { x: voile.trou.x + voile.trou.width; y: voile.trou.y; width: parent.width - x; height: voile.trou.height }
        Ombre { y: voile.trou.y + voile.trou.height; width: parent.width; height: parent.height - y }
        MouseArea { anchors.fill: parent; hoverEnabled: true; preventStealing: true; onWheel: w => { w.accepted = true }
        Moufle { active: false } }
        NumberAnimation on opacity { from: 0; to: 1; duration: 220 }
    }

    Panneau {
        id: carte
        width: fenetre.maxCarte
        height: colonne.height + 60 * Theme.u
        x: (fenetre.largeurLibre - width) / 2
        y: Math.max(tete.height - 8 * Theme.u, (fenetre.basLibre - height + tete.height * 0.6) / 2)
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

        Figure {
            id: tete
            readonly property bool large: ["traineau", "troupeau"].includes(modele)
            anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.top; bottomMargin: (large ? -26 : -14) * Theme.u }
            modele: ({ renne: "renne", bonhomme: "bonhomme_neige" })[fenetre.f.image] ?? fenetre.f.image ?? "cadeau"
            width: (large ? 460 : 210) * Theme.u; height: (fenetre.aCote && Theme.portrait ? 115 : 170) * Theme.u
            visible: !Theme.logiciel
        }
        Column {
            id: colonne
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 34 * Theme.u; topMargin: 48 * Theme.u }
            spacing: 18 * Theme.u

            Texte { width: parent.width; text: fenetre.f.titre; font.family: Theme.titre; taille: 46; color: Theme.or }
            Flickable {
                id: defilement
                readonly property real place: fenetre.basLibre - tete.height - contenu.height - 150 * Theme.u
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
