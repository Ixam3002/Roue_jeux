import QtQuick

// Assemble le décor, le plateau, les mini-jeux et les fenêtres.
Item {
    id: racine

    property bool anime: true
    readonly property int nbFarces: farces.enCours.length
    readonly property bool enJeu: pont.jeu.genre !== undefined
    readonly property bool fenetreOuverte: pont.fenetre.numero !== undefined
    readonly property bool calme: anime && !enJeu && !fenetreOuverte
    property var dernierJeu: ({ genre: "", phase: "", titre: "", pot: 0, consigne: "", reponse: "", duree: 1, restant: 1, boutons: [], joueurs: [] })

    width: 1600; height: 900
    focus: true
    Binding { target: Theme; property: "largeur"; value: racine.width }
    Binding { target: Theme; property: "hauteur"; value: racine.height }

    Keys.onPressed: e => {
        if (e.key === Qt.Key_Space && !e.isAutoRepeat) { pont.presserRoue(); e.accepted = true }
        else if (e.key === Qt.Key_F11) { pont.basculerPleinEcran(); e.accepted = true }
    }
    Keys.onReleased: e => { if (e.key === Qt.Key_Space && !e.isAutoRepeat) pont.relacherRoue() }

    // pour les captures et les tests
    function lancerFigurant(nom, depart) { if (passages.item) passages.item.lancer(nom, depart) }
    function lancerFarce(genre) { farces.farceur(width / 2, height, genre) }
    function lancerScene(nom) { const m = decor.monde; if (m) { if (nom === "fenetre") m.fenetre(1); else m.visite(nom) } }

    Decor { id: decor; anchors.fill: parent; voulue: pont.enPartie ? (pont.manche - 1) % 3 : 0 }

    Titre {
        id: titre
        visible: pont.enPartie && pont.fenetre.genre !== "tirage"
        x: Theme.portrait ? (parent.width - width) / 2 : scores.x + (parent.width - scores.x - width) / 2 - 40 * Theme.u
        y: 12 * Theme.u
    }

    Item {
        id: plateau
        // en portrait : roue, énigme puis scores, de haut en bas
        readonly property real yEnigme: Theme.portrait ? roue.y + roue.height + 26 * Theme.u : 112 * Theme.u
        readonly property real hEnigme: Theme.portrait ? 312 * Theme.u : height - yEnigme - 200 * Theme.u
        anchors.fill: parent
        visible: pont.enPartie
        RoueNoel {
            id: roue
            x: Theme.portrait ? 80 * Theme.u : 20 * Theme.u
            y: Theme.portrait ? 150 * Theme.u : 82 * Theme.u
            width: Theme.portrait ? parent.width - 160 * Theme.u : Math.min(parent.width * 0.4, parent.height * 0.75)
            height: Theme.portrait ? Math.min(width, parent.height * 0.36) : width
        }
        PanneauScores {
            id: scores
            x: Theme.portrait ? 14 * Theme.u : roue.x + roue.width + 26 * Theme.u
            y: Theme.portrait ? plateau.yEnigme + plateau.hEnigme + 26 * Theme.u : plateau.yEnigme
            width: Theme.portrait ? parent.width - 28 * Theme.u : 286 * Theme.u
            height: Theme.portrait ? parent.height - y - 46 * Theme.u : plateau.hEnigme
        }
        PanneauEnigme {
            id: enigme
            x: Theme.portrait ? 14 * Theme.u : scores.x + scores.width + 22 * Theme.u
            y: plateau.yEnigme
            width: parent.width - x - (Theme.portrait ? 14 : 20) * Theme.u
            height: plateau.hEnigme
        }
    }

    // Les figurants passent devant les panneaux, et laissent passer les clics.
    Loader {
        id: passages
        anchors.fill: parent
        Component.onCompleted: if (!Theme.logiciel) source = "monde/Passages.qml"
        Connections { target: passages.item; function onCadeauLache(x, y) { farces.lacher(x, y) } }
    }
    MouseArea { anchors.fill: parent; onPressed: mouse => { if (passages.item) passages.item.toucher(mouse.x, mouse.y); mouse.accepted = false } }
    Timer {         // un numéro à la fois, puis une longue pause
        property var programme: []
        interval: 20000; running: racine.calme; repeat: true
        onTriggered: {
            interval = 75000 + Math.random() * 60000
            if (!passages.item || !decor.monde) return
            if (Math.random() < 0.45) { decor.monde.scene(); return }        // une petite scène chez les habitants
            if (programme.length === 0) programme = Object.keys(passages.item.numeros).sort(() => Math.random() - 0.5)
            passages.item.lancer(Math.random() < 0.25 ? "traineau" : programme.pop())
        }
    }
    Farces { id: farces; anchors.fill: parent; scores: scores; enigme: enigme; roue: roue; titre: titre; permis: racine.calme }

    Row {
        id: outils
        anchors { right: parent.right; top: parent.top; margins: 16 * Theme.u }
        spacing: 8 * Theme.u
        component Outil: Bouton { taille: 26; leftPadding: 16 * Theme.u; rightPadding: leftPadding; padding: 8 * Theme.u; focusPolicy: Qt.NoFocus }
        Outil { text: pont.pleinEcran ? "❐" : "⛶"; couleur: Theme.gris; onClicked: pont.basculerPleinEcran(); Accessible.name: "Plein écran" }
        Outil { text: pont.sonActif ? "♫" : "♪"; couleur: pont.sonActif ? Theme.sapin : Theme.gris; onClicked: reglages.active = !reglages.active; Accessible.name: "Réglages du son" }
    }

    Loader {
        id: ecran
        anchors.fill: parent
        active: racine.enJeu; focus: racine.enJeu && !racine.fenetreOuverte
        sourceComponent: EcranJeu { j: racine.dernierJeu }
        onLoaded: item.forceActiveFocus()
    }
    Loader { id: fenetre; anchors.fill: parent; onLoaded: item.forceActiveFocus() }
    Loader { id: confettis; anchors.fill: parent; active: !Theme.logiciel; source: "Confettis.qml" }
    Loader { id: reglages; active: false; anchors { right: parent.right; top: outils.bottom; margins: 16 * Theme.u } sourceComponent: Reglages { onFerme: reglages.active = false } }

    Component.onCompleted: { pont.habiller(racine, false); suivreJeu(); suivreFenetre() }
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
