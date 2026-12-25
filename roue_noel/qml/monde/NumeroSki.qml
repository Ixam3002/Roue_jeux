import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Le Père Noël descend la colline en godille, finit par un dérapage parfait, prend la pose…
// et ses skis repartent tout seuls, droit sur nous.
Numero {
    id: ski
    readonly property var route: Trajet.construire([...points, [xe + 80 * sens, 330], [xe + 180 * sens, 395], [xe + 290 * sens, 405]])
    readonly property real frein: route.longueur - 210      // là où commence le dérapage
    property real d: 0
    property real v: 130
    property real cap: 0
    property real gite: 0                   // inclinaison dans le virage
    property real derape: 0                 // angle des skis par rapport à la trajectoire
    property string phase: "descente"
    property real depuis: 0                 // temps passé dans la phase
    property real recul: 0
    property real dernierePose: 0
    property real pasTrace: 0

    function passer(p) { phase = p; depuis = 0 }
    function avancer(dt) {
        t += dt; depuis += dt
        const s = Trajet.suivre(route, d)
        let x = s.x, z = s.z, y = sol.hauteur(x, z)
        const rad = s.cap * Math.PI / 180, dirx = Math.sin(rad), dirz = Math.cos(rad)

        if (phase === "descente") {
            const pentu = -pente(x, z, s.cap)
            v = Trajet.borner(v + (150 + pentu * 9 - Math.abs(s.virage) * 420) * dt, 120, 470)
            gite = Trajet.vers(gite, Trajet.borner(-s.virage * v * 0.42, -34, 34), 7, dt)
            derape = Trajet.vers(derape, Trajet.borner(s.virage * 46, -20, 20), 6, dt)      // les talons chassent un peu
            d += v * dt
            cap = s.cap + derape
            if (Math.abs(gite) > 13 && Math.random() < dt * 46) {        // gerbe à l'extérieur du virage
                const c = gite > 0 ? 1 : -1
                sol.gerbe.projeter(1, x - dirx * 34, y, z - dirz * 34, dirz * c, -dirx * c, 130, 110, 8)
            }
            if (d > frein) passer("derapage")
        } else if (phase === "derapage") {
            v = Math.max(0, v - 620 * dt)
            d += v * dt
            const k = Trajet.doux(depuis, 0, 0.42)
            derape = Trajet.vers(derape, -84 * sens * k, 12, dt)
            cap = s.cap + derape
            gite = Trajet.vers(gite, 30 * sens * Trajet.doux(v, 10, 260), 9, dt)       // penché contre la vitesse
            if (v > 40) sol.gerbe.projeter(Math.random() < dt * 200 ? 3 : 1, x + dirx * 24, y, z + dirz * 24, dirx, dirz, v * 0.75, 190, 13)
            if (v <= 0) passer("pose")
        } else {
            gite = Trajet.vers(gite, 0, 6, dt)
            if (phase === "pose" && depuis > 2.7) passer("repart")
            if (phase === "repart") {                                    // tout doucement d'abord…
                v = Math.min(640, v + (depuis < 1.5 ? 42 : 340) * dt)
                recul += v * dt
            }
            const r = cap * Math.PI / 180
            x += Math.sin(r) * recul; z += Math.cos(r) * recul; y = 0
            if (z > 1500 || depuis > 12) fini()
        }
        pasTrace += v * dt
        if (pasTrace > 15 && phase !== "pose") {
            pasTrace = 0
            const r = cap * Math.PI / 180, large = Math.abs(derape) > 40 ? 5 : 1
            for (const c of [-1, 1]) sol.traces.poser(x + Math.cos(r) * c * 10, y, z - Math.sin(r) * c * 10, large > 1 ? cap : s.cap, large > 1 ? 10 : 6, large > 1 ? 120 : 17, pente(x, z, s.cap))
        }
        lieu = { x: x, y: y, z: z }
        corps.position = Qt.vector3d(x, y + saut, z)
        corps.eulerRotation = Qt.vector3d(-pente(x, z, cap), cap, 0)
        noel.t = t
        noel.pose = attitude(s)
        noel.expression = phase === "descente" ? (Math.abs(gite) > 20 ? "effort" : "joie") : phase === "derapage" ? "effort" : phase === "pose" ? (depuis < 0.7 ? "effort" : "fier") : "peur"
        noel.vent = Trajet.vers(noel.vent, Trajet.doux(v, 90, 420), 5, dt)
    }
    function attitude(s) {
        if (phase === "descente") {         // fléchi, bras en avant ; un bâton se plante à chaque virage
            const g = gite / 34, plante = Math.max(0, 1 - Math.abs(s.virage) * 9)
            return { y: -11 - Math.abs(g) * 4, busteX: 27, busteZ: g * 15, busteY: -derape * 0.7, teteX: -20, teteY: 0, teteZ: g * 8,
                jgx: -46 - g * 13, jdx: -46 + g * 13, jgg: 78 + g * 20, jdg: 78 - g * 20,
                gx: -44 - (g < 0 ? plante * 24 : 0), dx: -44 - (g > 0 ? plante * 24 : 0), gz: 26, dz: 26, gc: -46, dc: -46 }
        }
        if (phase === "derapage")
            return { y: -17, busteX: 20, busteZ: -14 * sens, busteY: 26 * sens, teteY: 22 * sens, teteX: -10, jgx: -62, jdx: -50, jgg: 100, jdg: 84, gx: -30, dx: -34, gz: 62, dz: 44, gc: -30, dc: -30 }
        if (phase === "pose") {             // se redresse, salue la foule
            const k = Trajet.doux(depuis, 0.5, 1.1)
            return { y: -14 * (1 - k), busteX: 18 * (1 - k) - 5 * k, busteY: 0, teteY: 0, teteX: -4, teteZ: 4 * Math.sin(depuis * 5) * k, dx: -10, dz: 40 + 98 * k, dcz: 16 + Math.sin(t * 9) * 22 * k, dc: 0,
                gx: 10, gz: 38, gc: -52, jgx: -30 * (1 - k), jdx: -30 * (1 - k), jgg: 52 * (1 - k), jdg: 52 * (1 - k) }
        }
        const m = t * 13, k = Trajet.doux(depuis, 0.5, 1.3)      // moulinets affolés
        return { y: -6 - 5 * k, busteX: 14 + Math.sin(m * 0.7) * 20 * k, busteZ: Math.sin(m * 0.5) * 11 * k, teteY: 0, teteX: 26 * (1 - k) - 6, bouche: k, gx: (-m * 57) % 360 * k, dx: (-m * 57 + 180) % 360 * k, gz: 34, dz: 34, gc: -10, dc: -10,
            jgx: -16 + Math.sin(m * 0.8) * 24 * k, jdx: -16 - Math.sin(m * 0.8) * 24 * k, jgg: 30, jdg: 30, jgz: 7 * k, jdz: 7 * k }
    }

    Node {
        id: corps
        scale: Qt.vector3d(0.6, 0.6, 0.6)
        Node {
            eulerRotation.z: ski.gite
            Perso {
                id: noel
                y: 4; vivant: false; espece: "pere_noel"; bonnet: "#C22A3A"; manteau: "#C22A3A"; foulard: false; raideur: ski.phase === "repart" ? 30 : 11
                auPied: Component { Node {       // skis à plat sous les pieds, spatules relevées
                    y: -10; z: 8
                    Pave { l: 15; h: 4; p: 176; r: 2; teinte: "#D8A53C"; poli: 0.6 }
                    Trait { points: [0, 0, 84, 0, 2, 100, 0, 14, 116]; r: 4.4; bout: 3; teinte: "#D8A53C"; poli: 0.6 }
                    Pave { y: 5; l: 17; h: 7; p: 32; r: 3; teinte: "#3A3A44" } } }
                enMain: Component { Node {       // bâtons, pointe vers l'arrière
                    property int cote: 1
                    eulerRotation: Qt.vector3d(58, 0, 0)
                    Trait { points: [0, 14, 0, 0, -84, 0]; r: 2; teinte: "#C9D2E2"; poli: 0.7 }
                    Tourne { y: -74; anneau: [7, 1.8]; teinte: "#3A3A44" } } }
            }
        }
    }
}
