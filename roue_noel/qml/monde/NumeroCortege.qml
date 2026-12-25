import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Une troupe qui arrive du fond en file et sort sur un côté : rennes, lapins, train, livreurs ou famille.
Numero {
    id: cortege
    property string troupe: "famille"
    property bool droite: piste === 0 ? Math.random() < 0.5 : sens > 0
    readonly property int cote: droite ? 1 : -1
    readonly property var route: Trajet.construire([...points.slice(1), [xe + 90 * cote, 330], [xe + 360 * cote, 400], [xe + 900 * cote, 405], [xe + 2700 * cote, 400]])
    // membres : { modele, retard sur le premier, décalage latéral, échelle, couleur }
    readonly property var membres: ({
        rennes: [["renne", 0, 0, 0.62, "#C22A3A"], ["renne", 150, 26, 0.6, "#2E7D55"], ["renne", 330, -14, 0.38, "#D9A441"]],
        lapins: [["lapin", 0, 0, 0.72, "#C22A3A"], ["lapin", 80, 34, 0.58, "#2E7D55"], ["lapin", 135, -30, 0.5, "#D9A441"], ["lapin", 190, 12, 0.42, "#2F5FA8"]],
        train: [["loco", 0, 0, 0.64, ""], ["cadeaux", 112, 0, 0.64, "#2F5FA8"], ["lutin", 206, 0, 0.64, "#D9A441"]],
        livreurs: [["casse_noisette", 0, 0, 0.56, "#C22A3A"], ["porteur", 150, 0, 0.52, "#C22A3A"], ["porteur", 228, 0, 0.52, "#2E7D55"], ["paquet", 189, 0, 0.6, ""]],
        famille: [["pingouin", 0, 0, 0.62, "#C22A3A"], ["pingouin", 78, 8, 0.56, "#2E7D55"], ["pingouin", 142, -6, 0.36, "#D9A441"], ["pingouin", 188, 6, 0.32, "#2F5FA8"]]
    })[troupe] ?? []
    readonly property real allure: ({ rennes: 235, lapins: 300, train: 190, livreurs: 104, famille: 112 })[troupe] ?? 100
    property real d: 510
    property real v: allure
    property real pause: 0
    property bool pauseFaite: false
    property real avance: 0                 // le petit dernier rattrape ou double les autres
    property real gag: -1
    property real pasTrace: 0
    property bool siffle: false

    function avancer(dt) {
        t += dt
        const proche = Trajet.lieu(route, d)[2]             // les gags attendent d'être au premier plan
        if (troupe === "lapins" && !pauseFaite && proche > 260) { pauseFaite = true; pause = 2.0 }      // figés, oreilles dressées
        if (troupe === "train" && !siffle && proche > -1000) { siffle = true; sol.son("tchou_tchou") }     // il va sortir de derrière les panneaux
        if (pause > 0 && pause <= dt) sol.son("saut")
        pause = Math.max(0, pause - dt)
        const vif = troupe === "lapins" && pauseFaite ? 1.45 : 1
        if (troupe !== "lapins") d += v * dt
        else if (pause <= 0) d += allure * vif * 1.35 * Math.max(0, Math.sin(t * 7)) * dt
        if (gag < 0 && proche > 130 && (troupe === "famille" || troupe === "rennes")) gag = 0
        if (gag >= 0) {
            if (troupe === "famille" && gag < 0.5 && gag + dt >= 0.5) sol.son("saut")
            gag += dt
            if (troupe === "famille") avance += (gag < 0.5 ? 0 : 170 * (1 - Trajet.doux(gag, 1.6, 3.6))) * dt
            else avance += (gag < 1.4 ? -150 : gag < 4.2 ? 125 : 0) * dt
        }
        let marque = false
        pasTrace += v * dt; if (pasTrace > 24) { pasTrace = 0; marque = true }
        for (let i = 0; i < membres.length; i++) {
            const m = membres[i], o = file.objectAt(i), dernier = i === membres.length - 1 && (troupe === "famille" || troupe === "rennes")
            if (!o) continue
            const s = Trajet.suivre(route, d - m[1] + (dernier ? avance : 0)), r = s.cap * Math.PI / 180
            const lat = m[2] + (dernier && gag >= 0 && troupe === "famille" ? 40 * Trajet.doux(gag, 0.2, 0.8) : 0)
            const x = s.x + Math.cos(r) * lat, z = s.z - Math.sin(r) * lat, y = sol.hauteur(x, z)
            o.position = Qt.vector3d(x, y + saut, z)
            o.eulerRotation = Qt.vector3d(0, s.cap, 0)
            o.virage = s.virage; o.d = d - m[1]
            o.animer(dt, dernier ? gag : -1)
            if (i === 0) lieu = { x: x, y: y, z: z }
            if (marque && m[0] !== "paquet") for (const c of [-1, 1]) sol.traces.poser(x + Math.cos(r) * c * (troupe === "train" ? 28 : 7) * m[3] / 0.6, y, z - Math.sin(r) * c * (troupe === "train" ? 28 : 7) * m[3] / 0.6, s.cap, troupe === "train" ? 5 : 8, troupe === "train" ? 26 : 11)
        }
        if (d - membres[membres.length - 1][1] > route.longueur * 0.5 && Math.abs(Trajet.lieu(route, d - membres[membres.length - 1][1] + Math.min(0, avance))[0]) > 1500) fini()
    }

    Repeater3D {
        id: file
        model: cortege.membres
        Node {
            id: membre
            required property var modelData
            required property int index
            readonly property string genre: modelData[0]
            readonly property bool bete: genre === "renne" || genre === "lapin"
            readonly property bool rail: ["loco", "cadeaux", "lutin"].includes(genre)
            property real t: index * 1.3
            property real d: 0
            property real virage: 0
            property real gag: -1
            scale: Qt.vector3d(modelData[3], modelData[3], modelData[3])

            function animer(dt, g) {
                gag = g
                const base = ({ renne: 165, lapin: 300, casse_noisette: 84, porteur: 78, pingouin: 100 * modelData[3] })[genre] ?? 190
                t += dt * (genre === "lapin" ? 1 : Trajet.borner(cortege.v / base, 0.6, 2.2))
                if (genre === "lapin") t = cortege.t
            }
            Loader3D { active: membre.bete; sourceComponent: Quadrupede {
                eulerRotation: Qt.vector3d(0, -90, 0)
                readonly property bool chute: membre.genre === "renne" && membre.gag >= 0 && membre.gag < 1.4
                espece: membre.genre; vivant: false; t: membre.t; echarpe: membre.modelData[4]; nezRouge: membre.index === 0
                allure: membre.genre === "lapin" ? (cortege.pause > 0 ? "repos" : "bond") : "galop"
                // le faon s'étale de tout son long ; les lapins figés regardent vers nous
                pose: chute ? ({ y: -56 * Trajet.doux(membre.gag, 0, 0.3) * (1 - Trajet.doux(membre.gag, 1.0, 1.35)), ag: 78, ad: 60, rg: -74, rd: -58, agg: 0, adg: 8, rgg: 0, rdg: 8, teteZ: 22, gueule: 0.8, lacet: membre.gag * 90 - 50 })
                    : cortege.pause > 0.2 ? ({ teteY: (cortege.droite ? 1 : -1) * -70, teteZ: 10, queue: 0 }) : ({})
                raideur: 14 } }
            Loader3D { active: membre.rail; sourceComponent: Wagon {
                eulerRotation.y: -90; genre: membre.genre; caisse: membre.modelData[4]; route: membre.d; t: membre.t
                Volutes { visible: membre.genre === "loco"; x: 58; y: 160; t: cortege.t * 0.8; graine: 3; scale: Qt.vector3d(0.9, 0.7, 0.9) } } }
            Loader3D { active: ["casse_noisette", "porteur", "pingouin"].includes(membre.genre); sourceComponent: Perso {
                readonly property bool glisse: membre.genre === "pingouin" && membre.gag > 0.35
                espece: membre.genre === "porteur" ? "lutin" : membre.genre; habille: membre.genre !== "pingouin"; vivant: false; t: membre.t; posture: "marche"
                bonnet: membre.genre === "casse_noisette" ? "#2F5FA8" : membre.modelData[4]; manteau: membre.modelData[4]; echarpe: membre.genre === "pingouin" ? membre.modelData[4] : "#D9A441"
                expression: membre.genre === "porteur" ? "effort" : glisse ? "joie" : "neutre"
                y: glisse ? 20 : 0; eulerRotation.x: glisse ? 82 : 0; chevilles: glisse ? 0 : 1
                // porteurs : bras en l'air sous le paquet ; casse-noisette : ouvre la voie ; petit pingouin : sur le ventre
                pose: membre.genre === "porteur" ? ({ gz: 158, dz: 158, gx: 8, dx: 8, gc: 0, dc: 0, gcz: 8, dcz: 8, busteX: 4, teteX: -6 })
                    : membre.genre === "casse_noisette" ? ({ dz: 60 + Math.sin(membre.t * 3.4) * 50, dx: -30, dc: -20, teteY: Math.sin(membre.t * 1.1) * 40, gx: 0, gz: 10 })
                    : glisse ? ({ gz: 88 + Math.sin(membre.t * 6) * 12, dz: 88 - Math.sin(membre.t * 6) * 12, jgx: 20 + Math.sin(membre.t * 9) * 16, jdx: 20 - Math.sin(membre.t * 9) * 16, jgg: 14, jdg: 14, busteZ: 0, busteY: 0, teteX: -44, teteZ: 0, y: 0 })
                    : membre.index > 0 && membre.genre === "pingouin" ? ({ teteY: Math.sin(membre.t * 0.8 + membre.index) * 34 }) : ({}) } }
            Loader3D { active: membre.genre === "paquet"; sourceComponent: Colis {      // tangue au-dessus des porteurs
                y: 168 + Math.sin(cortege.t * 9.6) * 5; c: 132; papier: "#2F5FA8"; ruban: "#F4F0E8"
                eulerRotation: Qt.vector3d(Math.sin(cortege.t * 4.8) * 6, 0, Math.sin(cortege.t * 3.1) * 8 - membre.virage * 30) } }
        }
    }
}
