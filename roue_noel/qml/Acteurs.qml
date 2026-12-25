import QtQuick

// Les figurants : ils traversent l'écran quand ça leur chante. Un clic les fait sauter.
Item {
    id: scene

    property bool anime: true
    signal cadeauLache(real x, real y)  // le Père Noël a jeté un cadeau
    readonly property real u: Theme.u

    // nom : [acteurs [nom, largeur, retard], genre de trajet, durée (ms), hauteur, son]
    readonly property var numeros: ({
        luge:      [[["luge_pingouin", 170, 0]], "glisse", 9500, 0, ""],
        ski:       [[["ski_pere_noel", 180, 0]], "slalom", 12000, 0, "pere_noel"],
        skate:     [[["renne_skate", 170, 0]], "sol", 9000, 0, "grelot_rennes"],
        sapin:     [[["sapin_coureur", 120, 0]], "sol", 11000, 0, ""],
        jongleur:  [[["lutin_jongleur", 104, 0]], "sol", 20000, 0, ""],
        lapins:    [[["lapin", 62, 0], ["lapin", 50, 90], ["lapin", 42, 160]], "sol", 15000, 0, ""],
        famille:   [[["pingouin", 74, 0], ["pingouin", 48, 80], ["pingouin", 48, 135]], "sol", 24000, 0, ""],
        troupeau:  [[["renne", 130, 0], ["renne", 92, 140], ["renne", 130, 250]], "sol", 18000, 0, "grelot_rennes"],
        poursuite: [[["sapin_coureur", 105, 0], ["luge_pingouin", 140, 190]], "sol", 9000, 0, ""],
        ours:      [[["ours_polaire", 215, 0]], "sol", 22000, 0, ""],
        traineau:  [[["traineau_lutin", 400, 0]], "ciel", 15000, 0.13, "traineau_qui_passe"],
        baleine:   [[["baleine", 300, 0]], "ciel", 30000, 0.2, ""],
        ovni:      [[["ovni", 190, 0]], "ciel", 20000, 0.1, ""],
        dinde:     [[["dinde_parachute", 130, 0]], "chute", 17000, 0, ""],
        ballon:    [[["lutin_ballon", 100, 0]], "envol", 18000, 0, ""]
    })
    property var programme: []

    function melanger(liste) {
        const l = liste.slice()
        for (let i = l.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); [l[i], l[k]] = [l[k], l[i]] }
        return l
    }
    function lancer(nom, depart = 0) {
        const n = numeros[nom]
        return passage.createObject(scene, { acteurs: n[0], trajet: n[1], duree: n[2], haut: n[3], son: n[4], depart: depart })
    }

    Timer {         // un seul numéro à la fois, et de longues pauses entre deux
        interval: 20000; running: scene.anime; repeat: true
        onTriggered: {
            if (scene.programme.length === 0) scene.programme = scene.melanger(Object.keys(scene.numeros))
            // le traîneau (et ses lutins farceurs) revient un peu plus souvent que les autres
            scene.lancer(Math.random() < 0.2 ? "traineau" : scene.programme.pop())
            interval = 75000 + Math.random() * 60000
        }
    }

    component Figurant: Item {
        id: figurant
        property alias nom: sprite.nom
        property string son: ""
        property real saut: 0
        width: sprite.width; height: sprite.height
        Dessin {
            id: sprite
            width: figurant.width
            y: -figurant.saut * 120 * scene.u
            transform: Rotation { id: pirouette; origin.x: sprite.width / 2; origin.y: sprite.height / 2; axis { x: 0; y: 1; z: 0 } }
        }
        MouseArea {     // il saute, mais laisse passer le clic vers la roue ou le bouton derrière lui
            anchors.fill: parent
            onPressed: mouse => { cabriole.restart(); if (figurant.son) pont.jouerSon(figurant.son); mouse.accepted = false }
        }
        ParallelAnimation {
            id: cabriole
            SequentialAnimation {
                NumberAnimation { target: figurant; property: "saut"; to: 1; duration: 330; easing.type: Easing.OutQuad }
                NumberAnimation { target: figurant; property: "saut"; to: 0; duration: 620; easing.type: Easing.OutBounce }
            }
            NumberAnimation { target: pirouette; property: "angle"; from: 0; to: 720; duration: 900; easing.type: Easing.OutCubic }
        }
    }

    Component {
        id: passage
        Item {
            id: p
            property var acteurs: []
            property string trajet: "sol"
            property int duree: 9000
            property real haut: 0
            property real depart: 0
            property string son: ""
            property real t: depart
            readonly property real x0: Math.random() * 0.5 + 0.28
            readonly property real base: scene.height - 14 * scene.u
            property var largages: trajet === "ciel" && acteurs[0][0] === "traineau_lutin" && Math.random() < 0.6 ? [0.32, 0.6].slice(0, 1 + Math.floor(Math.random() * 2)) : []
            onTChanged: if (largages.length && t > largages[0]) {
                largages = largages.slice(1)
                scene.cadeauLache(t * (scene.width + 900 * scene.u) - 260 * scene.u, scene.height * haut + 120 * scene.u)
            }
            Component.onCompleted: if (son) pont.jouerSon(son)
            Repeater {
                model: p.acteurs
                Figurant {
                    required property var modelData
                    nom: modelData[0]
                    son: p.son
                    width: modelData[1] * scene.u
                    readonly property real avance: p.t * (scene.width + 900 * scene.u) - 420 * scene.u - modelData[2] * scene.u
                    x: p.trajet === "chute" || p.trajet === "envol" ? p.x0 * scene.width + Math.sin(p.t * 12) * 60 * scene.u : avance
                    y: {
                        const h = height
                        switch (p.trajet) {
                        case "ciel": return scene.height * p.haut + Math.sin(p.t * 14) * 22 * scene.u
                        case "chute": return -h + p.t * (scene.height + h * 1.2)
                        case "envol": return scene.height - p.t * (scene.height + h * 1.2)
                        case "glisse": return p.base - h - Math.max(0, 210 * (1 - p.t * 2.6)) * scene.u - Math.max(0, Math.sin((p.t - 0.5) * 12)) * (p.t > 0.5 && p.t < 0.76 ? 95 : 0) * scene.u
                        case "slalom": return p.base - h - (24 + Math.sin(p.t * 22) * 24) * scene.u
                        default: return p.base - h
                        }
                    }
                    rotation: {
                        switch (p.trajet) {
                        case "glisse": return p.t < 0.38 ? 14 : p.t > 0.5 && p.t < 0.76 ? (p.t - 0.5) / 0.26 * 360 : 0     // salto au tremplin
                        case "slalom": return Math.cos(p.t * 22) * 9
                        case "chute": case "envol": return Math.cos(p.t * 12) * 9
                        case "ciel": return Math.cos(p.t * 14) * -3
                        default: return 0
                        }
                    }
                }
            }
            NumberAnimation on t { from: p.depart; to: 1; duration: p.duree * (1 - p.depart); running: scene.anime; onFinished: p.destroy() }
        }
    }

    Figurant {
        nom: "bonhomme"
        width: 92 * scene.u
        x: scene.width * (Theme.portrait ? 0.75 : 0.655)
        y: scene.height - height - 14 * scene.u
    }
}
