import QtQuick

// Un lutin farceur : il surgit, guette, sautille jusqu'à sa cible, la dérègle, rit… puis répare et file.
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
    readonly property real t: (genre === "titre" ? 100 : 116) * Theme.u

    // --- briques ---
    function suivant() { if (etapes.length) { const e = etapes[0]; etapes = etapes.slice(1); e() } }
    function pause(ms) { return () => { minuteur.interval = ms; minuteur.restart() } }
    function pose(p, c = 0) { return () => { posture = p; cap = c; suivant() } }
    function dire(mot) { return () => { bulle.text = mot; suivant() } }
    function sauter(cible, hauteur = 120, duree = 520) {        // `cible` : fonction donnant le point d'arrivée
        return () => {
            const p = cible()
            vol.x0 = x; vol.y0 = y; vol.x1 = p.x; vol.y1 = p.y; vol.h = hauteur * Theme.u; vol.duree = duree
            cap = Math.max(-62, Math.min(62, (p.x - x) / Theme.u * 0.4))
            vol.restart()
        }
    }
    function chemin(cible, bonds) {         // plusieurs petits bonds, le dernier plus haut
        const l = []
        for (let i = 1; i <= bonds; i++) {
            const part = i / bonds
            l.push(sauter(() => { const a = depart, b = cible(); return Qt.point(a.x + (b.x - a.x) * part, a.y + (b.y - a.y) * Math.pow(part, 1.6)) }, i === bonds ? 130 : 80, 330 + 60 * (i === bonds)))
        }
        return l
    }
    property point depart

    // --- les numéros ---
    function numero() {
        const f = farces, rire = [pose("rire", -12), dire(f.rires[Math.floor(Math.random() * f.rires.length)])]
        const guet = [pose("furtif", -48), pause(420), pose("furtif", 48), pause(420)]
        if (genre === "score") {
            ligne = Math.floor(Math.random() * pont.joueurs.length)
            return [...guet, ...chemin(() => f.scores.place(ligne), 3), pose("tire", -58), dire("Hhhnnn…"), () => traction.restart(),
                () => { f.scores.tiree = -1; f.scores.farce = ligne; posture = "surprise"; suivant() },
                sauter(() => Qt.point(x + 46 * Theme.u, y + 40 * Theme.u), 70, 380), ...rire]
        }
        if (genre === "lettre") {
            const l = f.enigme.lettresVisibles()
            tuile = l[Math.floor(Math.random() * l.length)]
            const dessus = () => { const p = f.enigme.place(tuile); return Qt.point(p.x, p.y - f.enigme.pavage.cote * 0.42) }
            const pilon = [() => { f.enigme.secouee = tuile; suivant() }, pause(110), () => { f.enigme.secouee = null; suivant() }]
            return [...guet, ...chemin(dessus, 3), ...pilon, sauter(dessus, 90, 380), ...pilon, sauter(dessus, 140, 460), ...pilon,
                () => { f.enigme.farce = tuile; suivant() }, pose("assis", -20), dire("Quelle lettre ?"), pause(1900), ...rire]
        }
        if (genre === "titre") {
            const l = [...guet, ...chemin(() => f.titre.place(1), 3), () => { f.titre.cassees = 1; suivant() }]
            for (let n = 2; n <= 4; n++) l.push(sauter(() => f.titre.place(n), 60, 340), () => { f.titre.cassees = n; suivant() })
            return [...l, ...rire]
        }
        if (genre === "ampoules")
            return [...guet, ...chemin(() => f.roue.mapToItem(null, f.roue.width * 0.86, f.roue.height * 0.24), 3), pose("tire", -40), dire("Et je tourne…"), () => devisse.restart(), ...rire]
        const lancers = []
        for (let i = 0; i < 5; i++) lancers.push(pose("furtif", 30), pause(170), pose("lance", -30), () => { f.impact(); suivant() }, pause(210))
        return [...guet, ...chemin(() => Qt.point((0.35 + Math.random() * 0.3) * f.width, f.height * 0.95), 2), dire("Bataille !"), ...lancers, ...rire]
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
        for (const a of [minuteur, vol, traction, devisse, sejour, surgit]) a.stop()
        ecrase = 0; corps.scale = 1
        const sortie = [pose("saute"), sauter(() => Qt.point(x + 130 * Theme.u, farces.height + 260 * Theme.u), 170, 780), () => destroy()]
        if (vite) { reparer(); etapes = sortie }
        else {
            if (attrape) pont.jouerSon("grelot_rennes")
            etapes = [pose("surprise"), dire(attrape ? "Aïe ! D'accord, je répare…" : "Oups, je range !"),
                sauter(() => Qt.point(x, y), attrape ? 110 : 40, 420), () => { reparer(); suivant() }, pose("coucou"), pause(900), ...sortie]
        }
        suivant()
    }

    Component.onCompleted: {
        depart = Qt.point(x, y)
        const surPlace = () => Qt.point(x, y)
        etapes = [...numero(), () => { sejour.start(); suivant() }, pause(1500), sauter(surPlace, 34, 260), sauter(surPlace, 34, 260),
            pose("coucou", 24), pause(1100), pose("rire", 18), pause(1300), sauter(surPlace, 60, 340), pose("rire", -18)]
        surgit.start()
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
        onForceChanged: if (running) { farces.scores.traction = force * Theme.u; coquin.x = base + force * Theme.u }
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
            width: (10 + index % 3 * 5) * Theme.u; height: width; radius: width / 2; color: "white"
            opacity: a > 0 && a < 1 ? 0.8 * (1 - a) : 0
            x: (index - 2.5) * (9 + a * 20) * Theme.u - width / 2; y: -a * (10 + index % 2 * 12) * Theme.u - height / 2
        }
    }
    NumberAnimation { id: poussiere; property real a: 0; target: poussiere; property: "a"; from: 0; to: 1; duration: 420 }

    Figure {
        id: corps
        modele: "lutin"; posture: coquin.posture
        property real capDoux: coquin.cap
        Behavior on capDoux { NumberAnimation { duration: 180; easing.type: Easing.OutQuad } }
        cap: capDoux
        reglages: ({ bonnet: "#6B4A9C", manteau: "#6B4A9C", echarpe: "#D9A441" })
        width: coquin.t; height: width
        x: -width / 2; y: -height * 0.92
        scale: 0; transformOrigin: Item.Bottom
        transform: Scale { origin.x: corps.width / 2; origin.y: corps.height * 0.92; xScale: 1 + coquin.ecrase * 0.7; yScale: 1 - coquin.ecrase }
        MouseArea { anchors.fill: parent; anchors.margins: 10 * Theme.u; Moufle {}
            onClicked: coquin.deguerpir(true) }
    }
    Rectangle {
        visible: bulle.text !== ""
        x: Math.max(8 * Theme.u - coquin.x, Math.min(corps.width * 0.2, coquin.farces.width - coquin.x - width - 8 * Theme.u))
        y: Math.max(8 * Theme.u - coquin.y, corps.y - height * 0.6)
        width: bulle.implicitWidth + 24 * Theme.u; height: 36 * Theme.u; radius: height / 2; color: "white"
        scale: 0; transformOrigin: Item.BottomLeft
        Texte { id: bulle; anchors.centerIn: parent; wrapMode: Text.NoWrap; taille: 17; color: "#4B2A7B"; onTextChanged: apparait.restart() }
        NumberAnimation on scale { id: apparait; running: false; from: 0; to: 1; duration: 320; easing.type: Easing.OutBack }
    }
}
