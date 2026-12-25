import QtQuick

Panneau {
    id: scores

    property int tiree: -1              // ligne qu'un lutin est en train de tirer, et de combien
    property real traction: 0
    property int farce: -1              // ligne emportée par un lutin farceur (affichage seulement)
    function place(i) { return liste.mapToItem(null, (i % colonnes) * (largeurLigne + 12 * Theme.u) + largeurLigne * 0.8, (Math.floor(i / colonnes) + 0.5) * pas) }

    readonly property int nombre: pont.joueurs.length
    readonly property real meilleur: Math.max(0, ...pont.joueurs.map(j => j.score))
    readonly property int colonnes: Theme.portrait ? 2 : 1
    readonly property int lignes: Math.ceil(nombre / colonnes)
    readonly property real pas: Math.min(62 * Theme.u, liste.height / Math.max(1, lignes))
    readonly property real largeurLigne: (liste.width - (colonnes - 1) * 12 * Theme.u) / colonnes

    Texte {
        id: titre
        anchors { top: parent.top; left: parent.left; right: parent.right; topMargin: (Theme.portrait ? 14 : 22) * Theme.u }
        text: "La hotte des scores"; font.family: Theme.titre; taille: 36; color: Theme.or
    }
    Texte {
        id: manche
        anchors { top: titre.bottom; left: parent.left; right: parent.right }
        text: "Manche " + pont.manche + "  •  Tour " + pont.tour; taille: 20; color: Theme.brume
    }
    Item {
        id: liste
        anchors { top: manche.bottom; bottom: jauge.top; left: parent.left; right: parent.right; margins: 16 * Theme.u }
        Repeater {
            model: scores.nombre
            Rectangle {
                id: ligne
                required property int index
                readonly property var j: pont.joueurs[index] ?? ({ nom: "", score: 0, mise: 0, actif: false, couleur: "#888888" })
                property real points: j.score
                Behavior on points { NumberAnimation { duration: 900; easing.type: Easing.OutCubic } }
                onPointsChanged: if (Math.abs(points - j.score) > 1 && !bond.running) bond.restart()

                width: scores.largeurLigne; height: scores.pas - 6 * Theme.u
                readonly property bool chipee: scores.farce === index
                x: (index % scores.colonnes) * (width + 12 * Theme.u) + (chipee ? 74 * Theme.u : 0) + (scores.tiree === index ? scores.traction : 0)
                y: Math.floor(index / scores.colonnes) * scores.pas + (chipee ? 26 * Theme.u : 0)
                rotation: chipee ? 13 : 0
                z: chipee ? 5 : 0
                Behavior on x { SpringAnimation { spring: 3; damping: 0.2 } }
                Behavior on y { enabled: scores.farce >= 0 || remise.running; SpringAnimation { id: remise; spring: 3; damping: 0.2 } }
                Behavior on rotation { SpringAnimation { spring: 3; damping: 0.12; epsilon: 0.1 } }
                radius: Math.min(16 * Theme.u, height / 2)
                color: j.actif ? j.couleur : Theme.verreClair
                border { width: j.actif ? 2.5 * Theme.u : 0; color: Theme.or }
                Behavior on color { ColorAnimation { duration: 350 } }
                scale: j.actif ? 1.025 : 1
                Behavior on scale { SpringAnimation { spring: 4; damping: 0.3 } }

                Rectangle {
                    id: pastille
                    x: 8 * Theme.u; anchors.verticalCenter: parent.verticalCenter
                    width: Math.min(38 * Theme.u, ligne.height * 0.8); height: width; radius: width / 2
                    color: Qt.lighter(ligne.j.couleur, ligne.j.actif ? 1.35 : 1.0)
                    Texte { anchors.centerIn: parent; text: ligne.j.nom.charAt(0).toUpperCase(); color: Theme.encre(parent.color); font.pixelSize: parent.width * 0.6 }
                }
                Texte {     // couronne du meneur
                    visible: ligne.j.score > 0 && ligne.j.score === scores.meilleur
                    text: "★"; color: Theme.or; font.pixelSize: pastille.width * 0.62
                    x: pastille.x + pastille.width * 0.62; y: pastille.y - height * 0.32
                }
                Texte {
                    anchors { left: pastille.right; leftMargin: 14 * Theme.u; right: mise.left; verticalCenter: parent.verticalCenter }
                    horizontalAlignment: Text.AlignLeft; wrapMode: Text.NoWrap; elide: Text.ElideRight
                    text: ligne.j.nom; font.pixelSize: Math.min(25 * Theme.u, ligne.height * 0.62)
                    color: ligne.j.actif ? Theme.encre(ligne.j.couleur) : Theme.neige
                }
                Rectangle {
                    id: mise
                    anchors { right: total.left; rightMargin: 8 * Theme.u; verticalCenter: parent.verticalCenter }
                    visible: ligne.j.mise > 0
                    width: visible ? texteMise.implicitWidth + 16 * Theme.u : 0; height: texteMise.implicitHeight + 4 * Theme.u; radius: height / 2
                    color: Theme.or
                    Texte { id: texteMise; anchors.centerIn: parent; wrapMode: Text.NoWrap; text: "mise " + ligne.j.mise; taille: 15; color: "#3A2310" }
                }
                Texte {
                    id: total
                    anchors { right: parent.right; rightMargin: 14 * Theme.u; verticalCenter: parent.verticalCenter }
                    wrapMode: Text.NoWrap; text: Math.round(ligne.points)
                    font.pixelSize: Math.min(28 * Theme.u, ligne.height * 0.68); poids: 700
                    color: ligne.j.actif ? Theme.encre(ligne.j.couleur) : Theme.or
                    SequentialAnimation {
                        id: bond
                        NumberAnimation { target: total; property: "scale"; to: 1.45; duration: 180 }
                        NumberAnimation { target: total; property: "scale"; to: 1; duration: 650; easing.type: Easing.OutElastic }
                    }
                }
            }
        }
    }
    Item {
        id: jauge
        anchors { bottom: statut.top; left: parent.left; right: parent.right; margins: 22 * Theme.u; bottomMargin: 6 * Theme.u }
        height: 48 * Theme.u
        Texte { text: "Élan du lancer"; taille: 18; color: Theme.brume; anchors.left: parent.left }
        Texte { text: Math.round(pont.elan * 100) + " %"; taille: 18; color: pont.elan > 0 ? pont.couleurElan : Theme.brume; anchors.right: parent.right }
        Rectangle {
            anchors.bottom: parent.bottom
            width: parent.width; height: 18 * Theme.u; radius: height / 2
            color: "#40000000"; border { width: 1.5 * Theme.u; color: "#55FFFFFF" }
            Rectangle { x: 3 * Theme.u; anchors.verticalCenter: parent.verticalCenter; height: parent.height - 6 * Theme.u; radius: height / 2; width: pont.elan > 0 ? Math.max(height, (parent.width - 6 * Theme.u) * pont.elan) : 0; color: pont.couleurElan }
        }
    }
    Texte {
        id: statut
        anchors { bottom: parent.bottom; left: parent.left; right: parent.right; margins: 16 * Theme.u }
        height: (Theme.portrait ? 34 : 62) * Theme.u
        text: pont.statut; taille: 22; fontSizeMode: Text.Fit; minimumPixelSize: 8
        onTextChanged: arrivee.restart()
        NumberAnimation { id: arrivee; target: statut; property: "scale"; from: 0.7; to: 1; duration: 450; easing.type: Easing.OutBack }
    }
}
