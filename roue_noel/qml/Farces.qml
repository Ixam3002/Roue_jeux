import QtQuick

// Cadeaux jetés du traîneau : à l'atterrissage, un lutin farceur en sort et dérègle l'interface.
// Rien ne touche à la partie : tout est réparé au bout de quelques secondes, ou en cliquant le lutin.
Item {
    id: farces
    readonly property Item racine: farces

    required property Item scores
    required property Item enigme
    required property Item roue
    required property Item titre
    property bool permis: true          // pas de farce pendant une fenêtre ou un mini-jeu
    property var enCours: []            // genres déjà pris par un lutin

    readonly property var rires: ["Hi hi hi !", "Pas vu, pas pris !", "C'était déjà cassé !", "Joyeux bazar !", "Hé hé hé…"]

    property int colis: 0               // cadeaux en train de tomber
    readonly property bool enVol: colis > 0
    function lacher(x, y) { cadeau.createObject(farces, { x: x, depart: y }) }

    function choisir() {                // une farce possible, ou "" s'il n'y en a pas
        const p = titre.visible ? ["ampoules", "titre", "neige"] : ["ampoules", "neige"]
        if (pont.enPartie && pont.joueurs.length > 1) p.push("score", "score")
        if (pont.enPartie && enigme.lettresVisibles().length) p.push("lettre", "lettre")
        const libres = p.filter(g => !enCours.includes(g) && (pont.enPartie || g === "neige"))
        return libres.length ? libres[Math.floor(Math.random() * libres.length)] : ""
    }
    function farceur(x, y, genre = "", deLoin = false) {
        const g = genre || choisir()
        if (!g || !permis || g === "lettre" && !enigme.lettresVisibles().length) return null
        enCours = enCours.concat([g])
        return lutin.createObject(farces, { x: x, y: y, genre: g, deLoin: deLoin })
    }
    function liberer(g) { enCours = enCours.filter(e => e !== g) }
    function impact() { pont.jouerSon("boule_neige"); impactFlocon.createObject(boules, { x: (0.12 + Math.random() * 0.76) * width, y: (0.12 + Math.random() * 0.5) * height }) }

    Component {
        id: cadeau
        Item {
            id: colis
            property real depart: 0
            Component.onCompleted: farces.colis++
            Component.onDestruction: farces.colis--
            readonly property real arrivee: farces.height - 120 * Theme.u
            Figure {
                id: boite
                modele: "cadeau"; width: 110 * Theme.u; height: width; x: -width / 2
                y: colis.depart
                NumberAnimation on y { from: colis.depart; to: colis.arrivee; duration: 1900; easing.type: Easing.OutBounce; onFinished: ouverture.start() }
                NumberAnimation on rotation { from: -200; to: 0; duration: 1300; easing.type: Easing.OutQuad }
            }
            SequentialAnimation {
                id: ouverture
                NumberAnimation { target: boite; property: "scale"; to: 1.5; duration: 260; easing.type: Easing.InQuad }
                ScriptAction { script: { pont.jouerSon("cadeau_pop"); farces.farceur(colis.x, colis.arrivee) } }
                NumberAnimation { target: boite; property: "scale"; to: 0; duration: 180 }
                ScriptAction { script: colis.destroy() }
            }
        }
    }

    Component { id: lutin; LutinFarceur { farces: racine } }

    Item {      // boules de neige écrasées sur la vitre
        id: boules
        anchors.fill: parent
    }
    Component {
        id: impactFlocon
        Item {
            id: impact
            scale: 0
            Repeater {
                model: 11
                Rectangle {
                    required property int index
                    readonly property real a: index * 0.63
                    readonly property real r: index === 0 ? 0 : (34 + (index % 3) * 17) * Theme.u
                    width: (index === 0 ? 96 : 26 + (index % 4) * 11) * Theme.u; height: width; radius: width / 2
                    x: Math.cos(a) * r - width / 2; y: Math.sin(a) * r - height / 2; color: index % 2 ? "#FFFFFF" : "#EDF4FF"
                }
            }
            SequentialAnimation {
                running: true
                NumberAnimation { target: impact; property: "scale"; from: 0; to: 1; duration: 140; easing.type: Easing.OutBack }
                PauseAnimation { duration: 900 }
                ParallelAnimation {
                    NumberAnimation { target: impact; property: "y"; to: farces.height + 200 * Theme.u; duration: 2600; easing.type: Easing.InCubic }
                    NumberAnimation { target: impact; property: "opacity"; to: 0; duration: 2600; easing.type: Easing.InQuad }
                }
                ScriptAction { script: impact.destroy() }
            }
        }
    }
}
