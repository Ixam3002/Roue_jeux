import QtQuick

// Tirage de l'ordre : le cadeau tombe, tremble, explose, et les joueurs en jaillissent.
FocusScope {
    id: tirage
    required property var f
    property real chute: 0
    property real tremble: 0
    property real boum: 0
    property bool explose: false
    readonly property int nombre: f.joueurs.length
    readonly property int colonnes: Theme.portrait || nombre < 6 ? 1 : 2
    readonly property int lignes: Math.ceil(nombre / colonnes)

    function finir() { if (explose) pont.repondre(f.numero, { vu: true }); else if (!explosion.running) { suspense.stop(); chute = 1; explosion.start() } }

    anchors.fill: parent
    focus: true
    Keys.onReturnPressed: finir()
    Keys.onSpacePressed: finir()

    Rectangle { anchors.fill: parent; color: "#CC050B1C" }
    MouseArea { anchors.fill: parent; hoverEnabled: true; onClicked: if (!tirage.explose) tirage.finir(); Moufle { active: false } }

    Texte { id: titre; anchors.horizontalCenter: parent.horizontalCenter; y: 34 * Theme.u; text: tirage.explose ? "L'ordre de passage" : tirage.f.titre; font.family: Theme.titre; taille: 74; color: Theme.or }

    Image {         // halo derrière le cadeau
        anchors.centerIn: parent
        width: 1300 * Theme.u * (0.5 + tirage.tremble * 0.6); height: width
        visible: !tirage.explose
        source: "image://noel/bouffee"; opacity: 0.2 + tirage.tremble * 0.3
    }
    Loader {
        anchors.fill: parent
        Component.onCompleted: setSource(Theme.logiciel ? "Cadeau2D.qml" : "Cadeau3D.qml", {
            chute: Qt.binding(() => tirage.chute), tremble: Qt.binding(() => tirage.tremble), boum: Qt.binding(() => tirage.boum) })
    }

    Repeater {
        model: tirage.f.joueurs
        Rectangle {
            id: carte
            required property var modelData
            required property int index
            property real sortie: 0
            readonly property real h: Math.min(82 * Theme.u, (tirage.height - 330 * Theme.u) / tirage.lignes)
            readonly property real l: Math.min(560 * Theme.u, (tirage.width - 60 * Theme.u) / tirage.colonnes)
            readonly property real cx: tirage.width / 2 + (tirage.colonnes === 1 ? 0 : (Math.floor(index / tirage.lignes) - 0.5) * (l + 24 * Theme.u)) - l / 2
            readonly property real cy: (tirage.height - tirage.lignes * h) / 2 + (index % tirage.lignes) * h
            width: l; height: h - 12 * Theme.u; radius: 20 * Theme.u
            x: cx * sortie + (tirage.width - l) / 2 * (1 - sortie)
            y: cy * sortie + tirage.height * 0.55 * (1 - sortie) - Math.sin(Math.min(1, sortie) * Math.PI) * 170 * Theme.u
            scale: Math.max(0, sortie); visible: sortie > 0
            gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(carte.modelData.couleur, 1.25) } GradientStop { position: 1; color: carte.modelData.couleur } }
            border { width: (index === 0 ? 4 : 2) * Theme.u; color: index === 0 ? Theme.or : "#80FFFFFF" }
            transform: Rotation { origin.x: carte.width / 2; origin.y: carte.height / 2; axis { x: 1; y: 0.25; z: 0 } angle: (1 - carte.sortie) * 540 }
            Texte { id: rang; anchors { left: parent.left; leftMargin: 26 * Theme.u; verticalCenter: parent.verticalCenter } text: carte.index + 1; font { family: Theme.titre; pixelSize: carte.height * 0.72 } color: Theme.encre(carte.modelData.couleur) }
            Texte { anchors.centerIn: parent; width: parent.width - 150 * Theme.u; elide: Text.ElideRight; wrapMode: Text.NoWrap; text: carte.modelData.nom; font.pixelSize: carte.height * 0.5; color: Theme.encre(carte.modelData.couleur) }
            SequentialAnimation on sortie { running: tirage.explose
                PauseAnimation { duration: 250 + carte.index * 330 }
                NumberAnimation { to: 1; duration: 900; easing.type: Easing.OutBack } }
        }
    }
    Bouton { id: partir; visible: tirage.explose; anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 46 * Theme.u } text: "Que la fête commence !"; couleur: Theme.rouge; taille: 30; onClicked: tirage.finir() }
    Rectangle { id: eclair; anchors.fill: parent; color: "#FFF6D8"; opacity: 0; visible: opacity > 0 }

    SequentialAnimation {
        id: suspense
        running: true
        NumberAnimation { target: tirage; property: "chute"; to: 1; duration: 1100; easing.type: Easing.OutBounce }
        PauseAnimation { duration: 350 }
        NumberAnimation { target: tirage; property: "tremble"; to: 1; duration: 2100; easing.type: Easing.InQuad }
        ScriptAction { script: explosion.start() }
    }
    SequentialAnimation {
        id: explosion
        ScriptAction { script: { pont.jouerSon("cadeau_pop"); pont.jouerSon("bravo"); pont.fete(2) } }
        ParallelAnimation {
            NumberAnimation { target: tirage; property: "boum"; from: 0.001; to: 1; duration: 1700; easing.type: Easing.OutQuad }
            SequentialAnimation {
                NumberAnimation { target: eclair; property: "opacity"; to: 0.95; duration: 70 }
                ScriptAction { script: tirage.explose = true }
                NumberAnimation { target: eclair; property: "opacity"; to: 0; duration: 550 }
            }
        }
    }
}
