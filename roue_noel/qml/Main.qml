import QtQuick

// Assemble le décor, le plateau, les mini-jeux et les fenêtres.
Item {
    id: racine

    property bool anime: true
    readonly property bool animationEnCours: !etoiles.libre || farces.enVol || nbFarces > 0 || !(passages.item?.libre ?? true) || !(decor.monde?.sol.libre ?? true) || (decor.monde?.animee ?? false)
    readonly property bool reglagesOuverts: reglages.active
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
    function lancerFigurant(nom, secondes) {
        if (nom === "etoiles") { etoiles.lancer(); return } if (nom === "traineau") { if (passages.item) passages.item.lancer(nom, secondes) } else if (decor.monde) decor.monde.sol.lancer(nom, secondes) }
    function lancerFarce(genre) { farces.farceur((0.3 + Math.random() * 0.4) * width, height * 0.95, genre, true) }
    function ouvrirReglages() { reglages.active = true }
    function simulerNumero(nom) {           // joue un numéro en accéléré ; renvoie vrai s'il se termine
        if (nom === "traineau") { passages.item.lancer(nom, 60); return passages.item.libre }
        decor.monde.sol.lancer(nom, 90)
        return decor.monde.sol.libre
    }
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

    // Le traîneau passe devant les panneaux ; les autres numéros se jouent dans le décor (Sol.qml).
    Loader {
        id: passages
        anchors.fill: parent
        source: Theme.logiciel ? "" : "monde/Passages.qml"
        Connections { target: passages.item; function onCadeauLache(x, y) { farces.lacher(x, y) } }
    }
    Connections { target: decor.monde; function onEcranTouche() { farces.impact() } }
    PointHandler {      // simple observateur (une MouseArea ici cacherait les curseurs et prendrait les clics)
        onActiveChanged: if (active) {
            if (passages.item) passages.item.toucher(point.position.x, point.position.y)
            if (decor.monde) decor.monde.toucher(point.position.x, point.position.y)
        }
    }
    Animateur { actif: racine.calme; passages: passages.item; monde: decor.monde; farces: farces; etoiles: etoiles }
    EtoilesFilantes { id: etoiles; anchors.fill: parent }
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
    function suivreJeu() { if (pont.jeu.genre !== undefined) { dernierJeu = pont.jeu; reglages.active = false } reprendreFocus() }
    function suivreFenetre() {
        const f = pont.fenetre
        if (f.numero !== undefined) reglages.active = false       // le menu cacherait l'énigme
        if (f.numero === undefined) fenetre.source = ""
        else if (f.genre === "accueil" || f.genre === "tirage") fenetre.setSource(f.genre === "accueil" ? "Accueil.qml" : "Tirage.qml", { f: f })
        else fenetre.setSource("Fenetre.qml", { f: f, zoneEnigme: Qt.binding(() => pont.enPartie ? Qt.rect(enigme.x - 6 * Theme.u, enigme.y - 24 * Theme.u, enigme.width + 12 * Theme.u, enigme.height + 30 * Theme.u) : Qt.rect(0, 0, 0, 0)) })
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
