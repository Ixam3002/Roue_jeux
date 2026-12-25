import QtQuick

// Un lutin farceur : il surgit, guette, court jusqu'à sa cible, la dérègle, rit… puis répare et file vers l'horizon.
// `etapes` est la suite de son numéro ; chaque étape appelle suivant() quand elle est finie.
Item {
    id: coquin

    required property var farces            // Farces.qml : donne accès aux panneaux
    required property string genre          // score, lettre, titre, ampoules ou neige
    property var etapes: []
    property var tuile: null
    property int ligne: -1
    property bool fuit: false
    property string posture: "surprise"
    property real cap: 0
    property real ecrase: 0                 // > 0 : aplati, < 0 : étiré
    property real loin: 0                   // 0 : au premier plan, 1 : à l'horizon
    property real force: 0                  // voir monde/poses.js (traction, armement du bras)
    property bool jus: false                // en train de prendre le courant
    property bool suie: false               // … et juste après
    property bool deLoin: false             // arrive de l'horizon au lieu de sortir d'un cadeau
    readonly property real t: (genre === "titre" ? 100 : 116) * Theme.u

    // --- briques ---
    function suivant() { if (etapes.length) { const e = etapes[0]; etapes = etapes.slice(1); e() } }
    function pause(ms) { return () => { minuteur.interval = ms; minuteur.restart() } }
    function pose(p, c = 0) { return () => { posture = p; cap = c; suivant() } }
    function dire(mot) { return () => { bulle.text = mot; suivant() } }
    function sauter(cible, hauteur = 120, duree = 520) {        // `cible` : fonction donnant le point d'arrivée
        return () => {
            const p = cible()
            pont.jouerSon("saut")
            vol.x0 = x; vol.y0 = y; vol.x1 = p.x; vol.y1 = p.y; vol.h = hauteur * Theme.u; vol.duree = duree
            cap = Math.max(-62, Math.min(62, (p.x - x) / Theme.u * 0.4))
            vol.restart()
        }
    }
    function courir(cible, vitesse = 620) {      // au sol, à grandes foulées ; `cible` : fonction donnant le point d'arrivée
        return () => {
            const p = cible(), duree = Math.max(260, Math.abs(p.x - x) / Theme.u / vitesse * 1000)
            posture = "course"; cap = p.x > x ? 72 : -72
            trot.vers(p.x, p.y, loin, duree)
        }
    }
    function approcher(cible) {             // court jusque sous sa cible, prend son élan et bondit dessus
        const sous = () => { const p = cible(); return Qt.point(p.x + (p.x > x ? -1 : 1) * 90 * Theme.u, y) }
        return [courir(sous), pose("ramasse", 0), pause(260), pose("saute"), sauter(cible, 150, 760)]
    }
    function regler(nom, valeur) { return () => { coquin[nom] = valeur; suivant() } }

    // --- les numéros ---
    function numero() {
        const f = farces, rire = [pose("rit", -12), dire(f.rires[Math.floor(Math.random() * f.rires.length)])]
        const guet = [pose("guette", 0), pause(1000)]
        if (genre === "score") {            // il tire, tire… la ligne lâche et lui avec
            ligne = Math.floor(Math.random() * pont.joueurs.length)
            return [...guet, ...approcher(() => f.scores.place(ligne)), pose("tire", -58), dire("Hhhnnn…"), () => traction.restart(),
                () => { f.scores.tiree = -1; f.scores.farce = ligne; pont.jouerSon("casse"); force = 0; suivant() }, pose("chute", -30), dire("Oh !"),
                sauter(() => Qt.point(x + 60 * Theme.u, y + 46 * Theme.u), 90, 460), pose("sonne", -14), pause(1200), pose("secoue"), pause(600), ...rire]
        }
        if (genre === "lettre") {           // trampoline, jusqu'à ce que la lettre cède
            const l = f.enigme.lettresVisibles()
            tuile = l[Math.floor(Math.random() * l.length)]
            const dessus = () => { const p = f.enigme.place(tuile); return Qt.point(p.x, p.y - f.enigme.pavage.cote * 0.42) }
            const pilon = [() => { f.enigme.secouee = tuile; suivant() }, pause(110), () => { f.enigme.secouee = null; suivant() }]
            return [...guet, ...approcher(dessus), ...pilon, pose("saute"), sauter(dessus, 90, 420), ...pilon, sauter(dessus, 150, 520), ...pilon, pose("chute"), sauter(dessus, 230, 680), ...pilon,
                () => { f.enigme.farce = tuile; pont.jouerSon("casse"); suivant() }, pose("danse"), dire("Quelle lettre ?"), pause(1900), ...rire]
        }
        if (genre === "titre") {            // de lettre en lettre, puis la danse de la victoire
            const l = [...guet, ...approcher(() => f.titre.place(1)), () => { f.titre.cassees = 1; pont.jouerSon("casse"); suivant() }]
            for (let n = 2; n <= 4; n++) l.push(pose("saute"), sauter(() => f.titre.place(n), 60, 380), () => { f.titre.cassees = n; pont.jouerSon("casse"); suivant() })
            return [...l, pose("danse"), pause(1700), ...rire]
        }
        if (genre === "ampoules")           // il dévisse… sans avoir coupé le courant
            return [...guet, ...approcher(() => f.roue.mapToItem(null, f.roue.width * 0.86, f.roue.height * 0.24)), regler("force", 0.35), pose("tire", -40), dire("Et je tourne…"), () => devisse.restart(),
                regler("force", 0), pose("electrocute"), () => { pont.jouerSon("casse"); suivant() }, dire("Bzzzzt !"), regler("jus", true), pause(1000), regler("jus", false), regler("suie", true), () => { poussiere.restart(); suivant() },
                pose("sonne", 10), dire("Ouille…"), pause(1500), pose("secoue"), pause(650), regler("suie", false), ...rire]
        const lancers = []                  // neige : il tasse, arme, lance vers la vitre
        for (let i = 0; i < 4; i++) lancers.push(pose("ramasse", 24), pause(480), regler("force", 0), pose("vise", i % 2 ? 24 : -24), () => tir.restart())
        return [...guet, courir(() => Qt.point((0.4 + Math.random() * 0.2) * f.width, f.height * 0.96)), dire("Bataille !"), ...lancers, regler("force", 0), pose("nargue"), pause(1400), ...rire]
    }

    function reparer() {
        if (genre === "score") { farces.scores.tiree = -1; farces.scores.farce = -1 }
        else if (genre === "lettre") { farces.enigme.secouee = null; farces.enigme.farce = null }
        else if (genre === "ampoules") { devisse.stop(); farces.roue.panne = 0 }
        else if (genre === "titre") farces.titre.cassees = 0
    }
    function deguerpir(attrape, vite = false) {
        if (fuit) return
        fuit = true
        for (const a of [minuteur, vol, trot, tir, traction, devisse, sejour, surgit]) a.stop()
        ecrase = 0; corps.scale = 1; force = 0; jus = false; suie = false; loin = 0
        const sortie = [pose("saute"), sauter(() => Qt.point(x + 130 * Theme.u, farces.height + 260 * Theme.u), 170, 780), () => destroy()]
        const neige = () => Qt.point(x + (x < farces.width / 2 ? 60 : -60) * Theme.u, farces.height * 0.95)
        const horizon = () => { posture = "course"; cap = x > farces.width * 0.47 ? -155 : 155; trot.vers(farces.width * 0.47, farces.height * 0.8, 1, 2600) }
        if (vite) { reparer(); etapes = sortie }
        else {
            if (attrape) pont.jouerSon("grelot_rennes")
            etapes = [pose("surpris"), dire(attrape ? "Aïe ! D'accord, je répare…" : "Oups, je range !"),
                sauter(() => Qt.point(x, y), attrape ? 110 : 40, 420), () => { reparer(); suivant() }, pose("salut"), pause(1500), pose("chute"), sauter(neige, 90, 700), pose("secoue"), pause(450), horizon, () => destroy()]
        }
        suivant()
    }

    Component.onCompleted: {
        const surPlace = () => Qt.point(x, y)
        etapes = [...numero(), () => { sejour.start(); suivant() }, pause(1700), pose("nargue", 14), pause(1500), pose("danse"), pause(1700),
            pose("saute"), sauter(surPlace, 60, 380), pose("rit", -14)]
        if (deLoin) {                       // du fond de la plaine jusqu'à nous
            const x1 = x, y1 = y
            corps.scale = 1; loin = 1; x = farces.width * 0.47; y = farces.height * 0.8; posture = "course"; cap = x1 < x ? -25 : 25
            trot.vers(x1, y1, 0, 1900)
        } else surgit.start()
    }
    Component.onDestruction: { reparer(); farces.liberer(genre) }
    Connections { target: coquin.farces; function onPermisChanged() { if (!coquin.farces.permis) coquin.deguerpir(false, true) } }

    // --- mouvements ---
    Timer { id: minuteur; onTriggered: coquin.suivant() }
    Timer { id: sejour; interval: 6500; onTriggered: coquin.deguerpir(false) }
    SequentialAnimation {   // jaillit du cadeau
        id: surgit
        ParallelAnimation {
            NumberAnimation { target: corps; property: "scale"; from: 0; to: 1; duration: 260; easing.type: Easing.OutBack }
            SequentialAnimation {
                NumberAnimation { target: coquin; property: "ecrase"; from: -0.5; to: 0.25; duration: 260 }
                NumberAnimation { target: coquin; property: "ecrase"; to: 0; duration: 520; easing.type: Easing.OutElastic }
            }
        }
        ScriptAction { script: coquin.suivant() }
    }
    ParallelAnimation {     // course au sol, éventuellement dans la profondeur
        id: trot
        property real x1; property real y1; property real l1; property int duree: 500
        function vers(x, y, l, d) { x1 = x; y1 = y; l1 = l; duree = d; restart() }
        NumberAnimation { target: coquin; property: "x"; to: trot.x1; duration: trot.duree }
        NumberAnimation { target: coquin; property: "y"; to: trot.y1; duration: trot.duree }
        NumberAnimation { target: coquin; property: "loin"; to: trot.l1; duration: trot.duree }
        onFinished: coquin.suivant()
    }
    SequentialAnimation {   // arme le bras, puis lâche la boule
        id: tir
        NumberAnimation { target: coquin; property: "force"; from: 0; to: 1; duration: 340; easing.type: Easing.OutQuad }
        NumberAnimation { target: coquin; property: "force"; to: 1.25; duration: 90 }
        ScriptAction { script: coquin.farces.impact() }
        NumberAnimation { target: coquin; property: "force"; to: 1.6; duration: 140 }
        PauseAnimation { duration: 160 }
        ScriptAction { script: coquin.suivant() }
    }
    SequentialAnimation {   // élan, envol, réception
        id: vol
        property real x0; property real y0; property real x1; property real y1
        property real h; property int duree: 500
        property real p: 0
        onPChanged: if (running) {
            coquin.x = x0 + (x1 - x0) * p
            coquin.y = y0 + (y1 - y0) * p - Math.sin(p * Math.PI) * h
        }
        NumberAnimation { target: coquin; property: "ecrase"; to: 0.26; duration: 110; easing.type: Easing.OutQuad }
        PropertyAction { target: vol; property: "p"; value: 0 }
        ParallelAnimation {
            NumberAnimation { target: vol; property: "p"; from: 0; to: 1; duration: vol.duree; easing.type: Easing.InOutSine }
            SequentialAnimation {
                NumberAnimation { target: coquin; property: "ecrase"; to: -0.2; duration: vol.duree * 0.3 }
                NumberAnimation { target: coquin; property: "ecrase"; to: -0.06; duration: vol.duree * 0.7 }
            }
        }
        ScriptAction { script: poussiere.restart() }
        NumberAnimation { target: coquin; property: "ecrase"; to: 0.28; duration: 70 }
        NumberAnimation { target: coquin; property: "ecrase"; to: 0; duration: 170; easing.type: Easing.OutBack }
        ScriptAction { script: coquin.suivant() }
    }
    SequentialAnimation {   // trois coups secs sur la ligne de score, de plus en plus forts
        id: traction
        property real force: 0
        onForceChanged: if (running) { coquin.force = force / 62; farces.scores.traction = force * Theme.u; coquin.x = base + force * Theme.u }
        property real base: 0
        ScriptAction { script: { traction.base = coquin.x; farces.scores.traction = 0; farces.scores.tiree = coquin.ligne } }
        NumberAnimation { target: traction; property: "force"; from: 0; to: 16; duration: 260; easing.type: Easing.OutQuad }
        NumberAnimation { target: traction; property: "force"; to: 3; duration: 170 }
        NumberAnimation { target: traction; property: "force"; to: 30; duration: 300; easing.type: Easing.OutQuad }
        NumberAnimation { target: traction; property: "force"; to: 8; duration: 180 }
        NumberAnimation { target: traction; property: "force"; to: 62; duration: 420; easing.type: Easing.InQuad }
        ScriptAction { script: coquin.suivant() }
    }
    SequentialAnimation {   // les ampoules s'éteignent une à une
        id: devisse
        NumberAnimation { target: coquin.farces.roue; property: "panne"; from: 0; to: 1; duration: 1900 }
        ScriptAction { script: coquin.suivant() }
    }

    Repeater {              // petit nuage de neige à la réception
        model: 6
        Rectangle {
            required property int index
            readonly property real a: poussiere.a
            width: (10 + index % 3 * 5) * Theme.u; height: width; radius: width / 2; color: coquin.suie ? "#6D6872" : "white"
            opacity: a > 0 && a < 1 ? 0.8 * (1 - a) : 0
            x: (index - 2.5) * (9 + a * 20) * Theme.u - width / 2; y: -a * (10 + index % 2 * 12) * Theme.u - height / 2
        }
    }
    NumberAnimation { id: poussiere; property real a: 0; target: poussiere; property: "a"; from: 0; to: 1; duration: 420 }

    Rectangle {             // halo du courant
        visible: coquin.jus; width: coquin.t * 0.95; height: width; radius: width / 2; x: -width / 2; y: -height * 0.95
        color: "#FFE98A"; border { width: 3 * Theme.u; color: "#FFFFFF" }
        SequentialAnimation on opacity { running: coquin.jus; loops: Animation.Infinite
            NumberAnimation { to: 0.95; duration: 45 } NumberAnimation { to: 0.35; duration: 60 } NumberAnimation { to: 0.8; duration: 30 } NumberAnimation { to: 0.25; duration: 70 } }
    }
    Figure {
        id: corps
        modele: "lutin"; posture: coquin.posture; parametre: coquin.force
        property real capDoux: coquin.cap
        Behavior on capDoux { NumberAnimation { duration: 180; easing.type: Easing.OutQuad } }
        cap: capDoux
        reglages: ({ bonnet: "#6B4A9C", manteau: "#6B4A9C", echarpe: "#D9A441" })
        width: coquin.t; height: width
        x: -width / 2; y: -height * 0.92
        scale: 0; transformOrigin: Item.Bottom
        transform: Scale { origin.x: corps.width / 2; origin.y: corps.height * 0.92; xScale: (1 + coquin.ecrase * 0.7) * (1 - 0.86 * coquin.loin); yScale: (1 - coquin.ecrase) * (1 - 0.86 * coquin.loin) }
        MouseArea { anchors.fill: parent; anchors.margins: 10 * Theme.u; Moufle {}
            onClicked: coquin.deguerpir(true) }
    }
    Rectangle {
        visible: bulle.text !== ""
        x: Math.max(8 * Theme.u - coquin.x, Math.min(corps.width * 0.2, coquin.farces.width - coquin.x - width - 8 * Theme.u))
        y: Math.max(8 * Theme.u - coquin.y, corps.y - height * 0.6)
        width: bulle.implicitWidth + 24 * Theme.u; height: 36 * Theme.u; radius: height / 2; color: "white"
        scale: 0; transformOrigin: Item.BottomLeft
        Texte { id: bulle; anchors.centerIn: parent; wrapMode: Text.NoWrap; taille: 17; color: "#4B2A7B"; onTextChanged: if (bulle.text !== "") { apparait.restart(); silence.restart() } }
        Timer { id: silence; interval: 2300; onTriggered: bulle.text = "" }
        NumberAnimation on scale { id: apparait; running: false; from: 0; to: 1; duration: 320; easing.type: Easing.OutBack }
    }
}
