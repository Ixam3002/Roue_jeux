import QtQuick

// Assemble le décor, le plateau, les mini-jeux et les fenêtres.
Item {
    id: racine

    property bool anime: true
    property real px: 0
    property real py: 0
    readonly property int nbFarces: farces.enCours.length
    readonly property bool enJeu: pont.jeu.genre !== undefined
    readonly property bool fenetreOuverte: pont.fenetre.numero !== undefined
    property var dernierJeu: ({ genre: "", phase: "", titre: "", pot: 0, consigne: "", reponse: "", duree: 1, restant: 1, boutons: [], joueurs: [] })

    width: 1600; height: 900
    focus: true
    Binding { target: Theme; property: "largeur"; value: racine.width }
    Binding { target: Theme; property: "hauteur"; value: racine.height }
    Binding { target: Theme; property: "logiciel"; value: racine.GraphicsInfo.api === GraphicsInfo.Software }

    Behavior on px { SmoothedAnimation { velocity: 1.6 } }
    Behavior on py { SmoothedAnimation { velocity: 1.6 } }
    HoverHandler { onPointChanged: { racine.px = point.position.x / racine.width * 2 - 1; racine.py = point.position.y / racine.height * 2 - 1 } }

    Keys.onPressed: e => {
        if (e.key === Qt.Key_Space && !e.isAutoRepeat) { pont.presserRoue(); e.accepted = true }
        else if (e.key === Qt.Key_F11) { pont.basculerPleinEcran(); e.accepted = true }
    }
    Keys.onReleased: e => { if (e.key === Qt.Key_Space && !e.isAutoRepeat) pont.relacherRoue() }

    function lancerFigurant(nom, depart) { acteurs.lancer(nom, depart) }     // pour les captures
    function lancerFarce(genre) { farces.farceur(width / 2, height, genre) }

    Decor { objectName: "decor"; anchors.fill: parent; px: racine.px; py: racine.py; voulue: pont.enPartie ? (pont.manche - 1) % 3 : 0 }
    Loader {
        anchors { left: parent.left; right: parent.right; top: parent.top }
        height: parent.height * 0.34
        function maj() { if (Theme.logiciel) source = ""; else setSource("Boules3D.qml", { px: Qt.binding(() => racine.px) }) }
        Component.onCompleted: if (racine.GraphicsInfo.api !== GraphicsInfo.Unknown) maj()
        Connections { target: racine.GraphicsInfo; function onApiChanged() { boules.maj() } }
        id: boules
    }
    Guirlande { width: parent.width; visible: !racine.enJeu }

    Titre { id: titre; visible: pont.enPartie && pont.fenetre.genre !== "tirage" && !Theme.portrait; anchors.horizontalCenter: parent.horizontalCenter; y: 26 * Theme.u }

    Item {
        id: plateau
        anchors.fill: parent
        visible: pont.enPartie
        RoueNoel {
            id: roue
            px: racine.px; py: racine.py
            x: Theme.portrait ? 60 * Theme.u : 24 * Theme.u
            y: Theme.portrait ? 190 * Theme.u : 178 * Theme.u
            width: Theme.portrait ? parent.width - 120 * Theme.u : Math.min(parent.width * 0.41, parent.height * 0.76)
            height: Theme.portrait ? Math.min(width, parent.height * 0.5) : Math.min(width, parent.height * 0.76)
        }
        PanneauScores {
            id: scores
            x: Theme.portrait ? 16 * Theme.u : roue.x + roue.width + 58 * Theme.u
            y: Theme.portrait ? roue.y + roue.height + 34 * Theme.u : 152 * Theme.u
            width: Theme.portrait ? (parent.width - 48 * Theme.u) * 0.46 : (parent.width - x - 96 * Theme.u) * 0.45
            height: Theme.portrait ? parent.height - y - 90 * Theme.u : parent.height - y - 186 * Theme.u
        }
        PanneauEnigme {
            id: enigme
            x: scores.x + scores.width + (Theme.portrait ? 16 : 66) * Theme.u
            y: scores.y; height: scores.height
            width: parent.width - x - (Theme.portrait ? 16 : 26) * Theme.u
        }
    }
    // devant les panneaux, sinon on ne les voit pas ; ils laissent passer les clics
    Acteurs { id: acteurs; anchors.fill: parent; anime: racine.anime && !racine.enJeu; onCadeauLache: (x, y) => farces.lacher(x, y) }
    Farces { id: farces; anchors.fill: parent; scores: scores; enigme: enigme; roue: roue; titre: titre; permis: racine.anime && !racine.fenetreOuverte && !racine.enJeu }

    Bouton { id: engrenage; anchors { right: parent.right; top: parent.top; margins: 20 * Theme.u } text: pont.sonActif ? "♫" : "♪"; taille: 30; couleur: pont.sonActif ? Theme.sapin : Theme.gris; leftPadding: 18 * Theme.u; rightPadding: leftPadding; focusPolicy: Qt.NoFocus; onClicked: reglages.active = !reglages.active; Accessible.name: "Réglages du son" }

    Loader {
        id: ecran
        anchors.fill: parent
        active: racine.enJeu; focus: racine.enJeu && !racine.fenetreOuverte
        sourceComponent: EcranJeu { j: racine.dernierJeu }
        onLoaded: item.forceActiveFocus()
    }
    Loader { id: fenetre; anchors.fill: parent; onLoaded: item.forceActiveFocus() }
    Loader { id: confettis; anchors.fill: parent; active: !Theme.logiciel; source: "Confettis.qml" }
    Loader { id: reglages; active: false; anchors { right: parent.right; top: engrenage.bottom; margins: 20 * Theme.u } sourceComponent: Reglages { onFerme: reglages.active = false } }

    Component.onCompleted: { suivreJeu(); suivreFenetre() }
    function suivreJeu() { if (pont.jeu.genre !== undefined) dernierJeu = pont.jeu; reprendreFocus() }
    function suivreFenetre() {
        const f = pont.fenetre
        if (f.numero === undefined) fenetre.source = ""
        else fenetre.setSource(({ accueil: "Accueil", tirage: "Tirage" }[f.genre] ?? "Fenetre") + ".qml", { f: f })
        reprendreFocus()
    }
    function reprendreFocus() {
        if (fenetreOuverte) return
        if (ecran.item) ecran.item.forceActiveFocus(); else forceActiveFocus()
    }
    Connections {
        target: pont
        function onJeuChange() { racine.suivreJeu() }
        function onFenetreChangee() { racine.suivreFenetre() }
        function onFete(force) { if (confettis.item) confettis.item.lancer(force) }
    }
}
