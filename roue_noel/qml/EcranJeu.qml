import QtQuick
import QtQuick.Shapes

// Écran commun aux mini-jeux ; tout l'état vient de mini_jeux.py.
FocusScope {
    id: ecran
    required property var j
    readonly property bool reponse: j.phase === "reponse"

    anchors.fill: parent
    focus: true
    Keys.onEscapePressed: pont.cliquerJeu("abandonner")
    Keys.onPressed: e => {
        if ([Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space].includes(e.key) && !reponse && j.boutons.length && j.boutons[0].possible) { pont.cliquerJeu(j.boutons[0].id); e.accepted = true }
    }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient { GradientStop { position: 0; color: "#F7135C38" } GradientStop { position: 1; color: "#F7062A1A" } }
        MouseArea { anchors.fill: parent; hoverEnabled: true; onWheel: w => { w.accepted = true }
        Moufle { active: false } }
        NumberAnimation on opacity { from: 0; to: 1; duration: 350 }
    }
    Texte { id: titre; anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 14 * Theme.u } text: ecran.j.titre; font.family: Theme.titre; taille: 66; color: Theme.or }
    Rectangle {
        id: pot
        anchors { left: parent.left; top: parent.top; margins: 26 * Theme.u }
        width: textePot.implicitWidth + 40 * Theme.u; height: 52 * Theme.u; radius: height / 2; color: Theme.rouge; border { width: 2 * Theme.u; color: Theme.or }
        Texte { id: textePot; anchors.centerIn: parent; wrapMode: Text.NoWrap; text: "Pot : " + ecran.j.pot + " points"; taille: 24 }
    }
    Bouton { anchors { right: parent.right; top: parent.top; margins: 26 * Theme.u } text: "✕"; couleur: Theme.gris; focusPolicy: Qt.NoFocus; onClicked: pont.cliquerJeu("abandonner") }

    Texte {
        id: consigne
        anchors { top: titre.bottom; horizontalCenter: parent.horizontalCenter; topMargin: 2 * Theme.u }
        width: parent.width - 80 * Theme.u
        text: ecran.j.consigne; taille: ecran.j.phase === "question" || ecran.reponse ? 44 : 34
        onTextChanged: apparition.restart()
        NumberAnimation { id: apparition; target: consigne; property: "scale"; from: 0.5; to: 1; duration: 500; easing.type: Easing.OutBack }
    }
    Rectangle {
        id: solution
        visible: ecran.reponse
        anchors { top: consigne.bottom; topMargin: 8 * Theme.u; horizontalCenter: parent.horizontalCenter }
        width: Math.min(parent.width - 40 * Theme.u, texteSolution.implicitWidth + 70 * Theme.u); height: visible ? 70 * Theme.u : 0; radius: height / 2
        color: "#FFF9EA"; border { width: 3 * Theme.u; color: Theme.or }
        Texte { id: texteSolution; anchors.centerIn: parent; width: Math.min(implicitWidth, ecran.width - 90 * Theme.u); fontSizeMode: Text.Fit; height: parent.height; wrapMode: Text.NoWrap; text: ecran.j.reponse; taille: 42; color: Theme.rouge; poids: 700 }
        transform: Rotation { origin.x: solution.width / 2; origin.y: solution.height / 2; axis { x: 1; y: 0; z: 0 } NumberAnimation on angle { running: ecran.reponse; from: 180; to: 0; duration: 700; easing.type: Easing.OutBack } }
    }

    Item {
        id: zone
        anchors { top: ecran.reponse ? solution.bottom : consigne.bottom; bottom: bas.top; left: parent.left; right: parent.right; margins: 20 * Theme.u }
        Loader {
            anchors.fill: parent
            sourceComponent: ({ memory: memory, souviens: souviens, image: image, musique: musique })[ecran.j.genre]
        }
    }

    Column {
        id: bas
        anchors { bottom: parent.bottom; left: parent.left; right: parent.right; margins: 30 * Theme.u }
        spacing: 16 * Theme.u
        Chrono { visible: ecran.j.phase === "cours"; anchors.horizontalCenter: parent.horizontalCenter; restant: ecran.j.restant; duree: ecran.j.duree; actif: visible }
        Texte { visible: ecran.reponse; width: parent.width; text: "Qui a trouvé ? (plusieurs choix possibles)"; taille: 26; color: Theme.brume }
        Flow {
            visible: ecran.reponse
            anchors.horizontalCenter: parent.horizontalCenter
            readonly property int parLigne: Math.min(ecran.j.joueurs.length, Theme.portrait ? 3 : 5)
            width: Math.min(parent.width, parLigne * 270 * Theme.u); spacing: 10 * Theme.u
            Repeater {
                model: ecran.j.joueurs.length
                Bouton {
                    required property int index
                    readonly property var q: ecran.j.joueurs[index] ?? ({ nom: "", couleur: "#888888", choisi: false })
                    width: 260 * Theme.u - 1
                    text: (q.choisi ? "✔ " : "") + q.nom; couleur: q.choisi ? q.couleur : "#3A465E"
                    onClicked: pont.cliquerJeu("joueur:" + index)
                }
            }
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 16 * Theme.u
            Repeater {
                model: ecran.j.boutons
                Bouton { required property var modelData; text: modelData.libelle; couleur: modelData.couleur; enabled: modelData.possible; taille: 30; onClicked: pont.cliquerJeu(modelData.id) }
            }
        }
    }

    Component {
        id: memory
        Item {
            id: serie
            readonly property int colonnes: Theme.portrait ? 5 : 10
            readonly property int lignes: 10 / colonnes
            readonly property real cote: Math.min(width / colonnes * 0.9, height / lignes / 1.42)
            readonly property bool face: ecran.j.phase === "cours" || ecran.reponse
            Repeater {
                model: ecran.j.cases.length
                Item {
                    id: case_
                    required property int index
                    readonly property var c: ecran.j.cases[index] ?? ({ image: "", numero: 0 })
                    readonly property bool visee: ecran.j.surligne === c.numero
                    width: serie.cote; height: serie.cote * 1.35
                    x: serie.width / 2 + (index % serie.colonnes - serie.colonnes / 2) * serie.cote * 1.1 + serie.cote * 0.05
                    y: serie.height / 2 + (Math.floor(index / serie.colonnes) - serie.lignes / 2) * serie.cote * 1.42
                    scale: visee ? 1.16 : 1; z: visee ? 2 : 0
                    Behavior on scale { SpringAnimation { spring: 3; damping: 0.2 } }
                    Item {
                        id: carte
                        width: parent.width; height: width
                        property real tour: serie.face ? 180 : 0
                        Behavior on tour { SequentialAnimation { PauseAnimation { duration: case_.index * 70 } NumberAnimation { duration: 620; easing.type: Easing.InOutBack } } }
                        transform: Rotation { origin.x: carte.width / 2; origin.y: carte.height / 2; axis { x: 0; y: 1; z: 0 } angle: carte.tour }
                        Rectangle {
                            visible: carte.tour < 90
                            anchors.fill: parent; radius: width * 0.14; border { width: 3 * Theme.u; color: Theme.or }
                            gradient: Gradient { GradientStop { position: 0; color: "#E0364C" } GradientStop { position: 1; color: "#8E0E22" } }
                            Texte { anchors.centerIn: parent; text: "★"; color: Theme.or; font.pixelSize: parent.width * 0.6 }
                        }
                        Rectangle {
                            visible: carte.tour >= 90
                            anchors.fill: parent; radius: width * 0.14; color: "white"
                            border { width: (case_.visee ? 8 : 3) * Theme.u; color: case_.visee ? Theme.rouge : Theme.or }
                            Image { anchors.fill: parent; anchors.margins: parent.width * 0.04; source: case_.c.image; sourceSize: Qt.size(264, 264); mirror: true; mipmap: true }
                        }
                    }
                    Texte { anchors { bottom: parent.bottom; horizontalCenter: parent.horizontalCenter } text: case_.c.numero; color: case_.visee ? "white" : Theme.or; font.pixelSize: serie.cote * 0.25; poids: 700 }
                }
            }
        }
    }
    Component {
        id: souviens
        Item {
            id: scene
            readonly property bool montree: ecran.j.phase === "cours" || ecran.reponse
            readonly property real l: Math.min(width / 3.3, (height - 60 * Theme.u) * 200 / 350)
            Row {
                anchors.centerIn: parent
                spacing: scene.l * 0.14
                Repeater {
                    model: ecran.j.personnages.length
                    Item {
                        id: perso
                        required property int index
                        readonly property var q: ecran.j.personnages[index] ?? ({ image: "", nom: "" })
                        width: scene.l; height: scene.l * 350 / 200 + 56 * Theme.u
                        Rectangle { anchors { fill: parent; bottomMargin: 50 * Theme.u } radius: 24 * Theme.u; color: "#22FFFFFF"; border { width: 2 * Theme.u; color: "#55FFFFFF" }
                            Texte { visible: !scene.montree; anchors.centerIn: parent; text: "?"; font.family: Theme.titre; font.pixelSize: scene.l * 0.8; color: Theme.or } }
                        Loader {
                            width: scene.l; height: scene.l * 350 / 200
                            sourceComponent: Theme.logiciel ? dessin : figurine
                            transformOrigin: Item.Bottom
                            scale: scene.montree ? 1 : 0
                            Behavior on scale { SequentialAnimation { PauseAnimation { duration: perso.index * 160 } NumberAnimation { duration: 520; easing.type: Easing.OutBack } } }
                            Component { id: figurine; Figure { modele: perso.q.espece ?? "lutin"; posture: perso.q.reglages?.posture ?? "coucou"; reglages: perso.q.reglages ?? ({}) } }
                            Component { id: dessin; Image { source: perso.q.image; sourceSize: Qt.size(440, 770); mipmap: true } }
                        }
                        Texte { visible: scene.montree; anchors { bottom: parent.bottom; horizontalCenter: parent.horizontalCenter } width: scene.l * 1.1; height: 48 * Theme.u; fontSizeMode: Text.Fit; text: perso.q.nom; taille: 26 }
                    }
                }
            }
        }
    }
    Component {
        id: image
        Item {
            Rectangle { anchors.centerIn: photo; width: photo.paintedWidth + 24 * Theme.u; height: photo.paintedHeight + 24 * Theme.u; radius: 10 * Theme.u; color: "white"; visible: photo.visible }
            Image { id: photo; anchors.fill: parent; anchors.margins: 12 * Theme.u; fillMode: Image.PreserveAspectFit; cache: false; source: ecran.j.image; visible: ecran.j.phase !== "pret" }
            Figure { visible: !photo.visible; modele: "cadeau"; width: height; height: Math.min(420 * Theme.u, parent.height); anchors.centerIn: parent }
        }
    }
    Component {
        id: musique
        Item {
            Row {       // égaliseur en sucres d'orge
                anchors.centerIn: parent
                height: Math.min(parent.height * 0.8, 340 * Theme.u); spacing: 14 * Theme.u
                Repeater {
                    model: 13
                    Rectangle {
                        id: barre
                        required property int index
                        property real niveau: 0.12
                        anchors.bottom: parent.bottom
                        width: 40 * Theme.u; height: parent.height * niveau; radius: width / 2
                        color: ["#C8172F", "#FFFFFF", "#1B7F47"][index % 3]; border { width: 2 * Theme.u; color: Theme.or }
                        SequentialAnimation on niveau {
                            running: ecran.j.phase === "cours"; loops: Animation.Infinite
                            NumberAnimation { to: 0.4 + ((barre.index * 53) % 60) / 100; duration: 260 + (barre.index * 71) % 240; easing.type: Easing.InOutSine }
                            NumberAnimation { to: 0.14; duration: 240 + (barre.index * 47) % 260; easing.type: Easing.InOutSine }
                        }
                    }
                }
            }
        }
    }
}
