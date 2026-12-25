import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Deux pingouins dévalent la colline. Dans le grand virage, le passager est éjecté : il finit sur le ventre,
// se relève, vexé… et la luge le ramasse au passage, la tête en bas.
Numero {
    id: luge
    readonly property int cote: piste === 1 ? -1 : 1         // côté où tout le monde sort
    readonly property var route: Trajet.construire([...points, ...[
        [[-190, 330], [-60, 420], [240, 418], [620, 400], [1000, 380], [1750, 380]],
        [[-340, 330], [-470, 420], [-740, 418], [-1100, 400], [-1800, 390]],
        [[390, 330], [520, 420], [800, 418], [1150, 400], [1800, 390]]][piste]])
    readonly property var glissade: Trajet.construire([     // le passager file entre deux maisons
        [[40, -930], [330, -640], [520, -420], [585, -150], [580, 120], [470, 330], [420, 402]],
        [[-620, -930], [-870, -640], [-900, -380], [-862, -100], [-862, 130], [-800, 330], [-740, 402]],
        [[760, -930], [950, -640], [1000, -380], [930, -120], [925, 120], [860, 330], [800, 402]]][piste])
    readonly property real ejection: Trajet.distanceDe(route, points[4][0], points[4][1]) - 158     // où le passager décroche
    readonly property real cache: Trajet.distanceDe(route, points[3][0], points[3][1])      // on ne la voit pas avant
    property real d: Trajet.distanceDe(route, points[1][0], points[1][1])
    property real v: 260
    property real cap: 0
    property real gite: 0
    property string passager: "assis"       // assis, glisse, debout, ramasse
    property real dp: 0
    property real vp: 0
    property real tourne: 0
    property real depuis: 0
    property real pasTrace: 0
    property real ou0: 0

    Component.onCompleted: {                // point de la glissade le plus proche du lieu d'éjection
        const p = Trajet.lieu(route, ejection)
        let m = 1e9
        for (let k = 0; k < glissade.longueur; k += 10) { const q = Trajet.lieu(glissade, k), e = Math.hypot(q[0] - p[0], q[2] - p[2]); if (e < m) { m = e; ou0 = k } }
    }
    function avancer(dt) {
        t += dt; depuis += dt
        const s = Trajet.suivre(route, d), x = s.x, z = s.z, y = sol.hauteur(x, z), pentu = -pente(x, z, s.cap)
        v = Trajet.borner(v + (pentu > 2 ? 120 + pentu * 11 : -26) * dt - Math.abs(s.virage) * 60 * dt, d < cache ? 260 : 90, 500)
        if (v < 330 && d > 1200) v = Trajet.vers(v, 330, 2, dt)
        d += v * dt
        gite = Trajet.vers(gite, Trajet.borner(-s.virage * v * 0.2, -13, 13), 8, dt)
        cap = Trajet.vers(cap, s.cap + Trajet.borner(s.virage * 60, -24, 24), 9, dt)       // l'arrière chasse
        const cahot = (Math.sin(d * 0.11) + Math.sin(d * 0.071)) * 0.9 * Trajet.doux(v, 100, 400)
        chassis.position = Qt.vector3d(x, y + Math.max(0, cahot) + saut, z)
        chassis.eulerRotation = Qt.vector3d(-pente(x, z, cap) + cahot * 0.7, cap, gite * 0.45)
        const r = s.cap * Math.PI / 180, r2 = cap * Math.PI / 180
        if (Math.abs(gite) > 5 && Math.random() < dt * 40) { const c = gite > 0 ? 1 : -1; sol.gerbe.projeter(1, x - Math.sin(r2) * 40, y, z - Math.cos(r2) * 40, Math.cos(r) * c, -Math.sin(r) * c, 120, 100, 8) }
        pasTrace += v * dt
        if (pasTrace > 16) { pasTrace = 0; for (const c of [-1, 1]) sol.traces.poser(x + Math.cos(r2) * c * 17, y, z - Math.sin(r2) * c * 17, s.cap, 5, 18, pente(x, z, s.cap)) }
        lieu = { x: x, y: y, z: z }

        // pilote : tire la corde, se penche dans le virage, puis cherche son passager des yeux
        const seul = passager === "glisse" || passager === "debout"
        pilote.t = t; pilote.vent = Trajet.doux(v, 90, 380)
        pilote.expression = seul ? "peur" : v > 300 ? "joie" : "effort"
        pilote.pose = { y: -34, busteX: 10 - pentu * 0.4, busteZ: gite * 1.9, busteY: seul ? Math.sin(t * 3) * 30 : 0, teteY: seul ? 150 * Trajet.doux(Math.sin(t * 1.7), 0.1, 0.6) : -s.virage * 60, teteX: -8,
            jgx: -84, jdx: -84, jgg: 12, jdg: 12, jgz: 9, jdz: 9, gx: -62, dx: -62, gz: 8 - gite, dz: 8 + gite, gc: -24, dc: -24, bouche: v > 260 ? 0.7 : 0.1, pointe: gite }

        // passager
        const siege = [-Math.sin(r2) * 27, 17, -Math.cos(r2) * 27]
        if (passager === "assis") {
            const panique = Trajet.doux(d, ejection - 420, ejection)
            ami.position = Qt.vector3d(x + siege[0] + Math.cos(r2) * panique * 13, y + siege[1] + saut + panique * 6, z + siege[2] - Math.sin(r2) * panique * 13)
            ami.eulerRotation = Qt.vector3d(-pente(x, z, cap), cap, gite * 0.5 - panique * 26)
            copain.expression = panique > 0.35 ? "peur" : "joie"
            copain.pose = { y: -34, jgx: -80, jdx: -80 + panique * 40, jgg: 14, jdg: 14, jgz: 16, jdz: 16 + panique * 24, gx: panique > 0.35 ? Math.sin(t * 24) * 50 : 0, dx: panique > 0.35 ? -Math.sin(t * 24) * 50 : 0, gz: 128 + Math.sin(t * 11) * 14, dz: 128 - Math.sin(t * 11) * 14, bouche: 0.6 + 0.4 * panique, busteZ: gite * 2, teteX: -10 }
            if (d > ejection) { sol.son("saut"); passager = "glisse"; depuis = 0; dp = ou0; vp = v * 1.05; tourne = cap; sol.gerbe.eclater(14, x, y, z, 150, 11) }
        } else if (passager === "glisse") {         // à plat ventre, en tournoyant, de moins en moins vite
            const q = Trajet.suivre(glissade, dp), reste = glissade.longueur - dp, h = sol.hauteur(q.x, q.z)
            vp = Math.max(24, Math.min(vp, Math.sqrt(2 * 150 * Math.max(0, reste)) + 20))
            dp += vp * dt; tourne += vp * 1.25 * dt
            const vol = Math.max(0, Math.sin(Math.min(1, depuis / 0.4) * Math.PI)) * 26        // il décolle à peine
            ami.position = Qt.vector3d(q.x, h + 16 + vol, q.z)
            ami.eulerRotation = Qt.vector3d(82, tourne, 0)
            copain.expression = "peur"
            copain.pose = { jgx: 24, jdx: 24, jgg: 20 + Math.sin(t * 20) * 14, jdg: 20 - Math.sin(t * 20) * 14, gz: 74 + Math.sin(t * 17) * 16, dz: 74 - Math.sin(t * 17) * 16, teteX: -46, bouche: 1 }
            if (Math.random() < dt * vp * 0.1) sol.gerbe.projeter(1, q.x, h, q.z, Math.random() - 0.5, 0.4, 90, 90, 7)
            if (Math.random() < dt * vp * 0.09) sol.traces.poser(q.x, h, q.z, q.cap, 30, 24, 0)
            if (reste < 6) { passager = "debout"; depuis = 0 }
        } else if (passager === "debout") {         // se relève, se secoue, boude
            const k = Trajet.doux(depuis, 0.2, 0.7), q = Trajet.lieu(glissade, glissade.longueur)
            const face = ((tourne % 360) + 360) % 360
            ami.position = Qt.vector3d(q[0], 16 * (1 - k), q[2])
            ami.eulerRotation = Qt.vector3d(82 * (1 - k), face + (360 - face) * k, 0)
            const secoue = depuis > 0.7 && depuis < 1.4 ? Math.sin(t * 44) : 0
            if (secoue && Math.random() < dt * 40) sol.gerbe.eclater(1, q[0], 60, q[2], 110, 6)
            copain.expression = depuis < 1.4 ? "sonne" : "effort"
            copain.pose = { busteZ: secoue * 12, teteZ: -secoue * 18, gz: 30 + Math.abs(secoue) * 40, dz: 30 + Math.abs(secoue) * 40, teteY: depuis > 1.5 ? -58 * cote : 0, gx: depuis > 1.5 ? -24 : 0, dx: depuis > 1.5 ? -24 : 0, gc: -50, dc: -50 }
            if (Math.hypot(q[0] - x, q[2] - z) < 62) { sol.son("boule_neige"); passager = "ramasse"; depuis = 0; sol.gerbe.eclater(18, q[0], 10, q[2], 190, 12) }
        } else {                                    // ramassé : culbute et finit la tête en bas, pattes en l'air
            const k = Math.min(1, depuis / 0.45), q = Trajet.lieu(glissade, glissade.longueur), e = 1 - Math.pow(1 - k, 2)
            const bx = x + siege[0], bz = z + siege[2]
            ami.position = Qt.vector3d(q[0] + (bx - q[0]) * e, y + (62 + saut) * e + Math.sin(k * Math.PI) * 80, q[2] + (bz - q[2]) * e)
            ami.eulerRotation = Qt.vector3d(-190 * e, cap + 180, 8 * Math.sin(t * 5))
            copain.expression = "sonne"
            copain.pose = { jgx: Math.sin(t * 11) * 34, jdx: -Math.sin(t * 11) * 34, jgg: 26, jdg: 26, gz: 60, dz: 60, teteX: 16 }
        }
        copain.t = t
        if (Math.abs(x) > 1500) fini()
    }

    Node {
        id: chassis
        scale: Qt.vector3d(0.6, 0.6, 0.6)
        Node {      // luge en bois, tournée vers +z
            Repeater3D { model: 4; Pave { required property int index; x: (index - 1.5) * 17; y: 25; z: -4; l: 14; h: 6; p: 150; r: 2.6; teinte: index % 2 ? "#B98553" : "#A97747" } }
            Repeater3D { model: [-1, 1]; Node { required property int modelData; x: modelData * 28
                Trait { points: [0, 4, -88, 0, 4, 62, 0, 12, 86, 0, 34, 98, 0, 46, 86]; r: 4; teinte: "#C22A3A"; poli: 0.6 }
                Trait { points: [0, 5, -48, 0, 22, -44]; r: 3.2; teinte: "#C22A3A" }
                Trait { points: [0, 5, 38, 0, 22, 34]; r: 3.2; teinte: "#C22A3A" }
                Trait { points: [0, 42, 92, -modelData * 12, 66, 66, -modelData * 6, 78, 52]; r: 1.8; teinte: "#E8D3A0" } } }
        }
        Perso { id: pilote; y: 28; z: 14; vivant: false; raideur: 9; espece: "pingouin"; habille: false; echarpe: "#D9A441"; bonnet: "#C22A3A" }
    }
    Node {
        id: ami
        scale: Qt.vector3d(0.47, 0.47, 0.47)
        Perso { id: copain; vivant: false; raideur: 16; espece: "pingouin"; habille: false; bonnet: "#2E7D55"; echarpe: "#2F5FA8"; chevilles: luge.passager === "debout" ? 1 : 0 }
    }
}
