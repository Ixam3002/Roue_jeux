import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Trois lutins plantent un sapin, se font la courte échelle pour poser l'étoile… et le troisième pousse trop fort.
// Le sapin leur tombe dessus, se relève sur quatre petites jambes et s'en va, poursuivi par le maladroit.
Numero {
    piste: Trajet.tirerPiste(1)             // pas à gauche : la roue cacherait le haut de la scène
    id: num
    readonly property real cx: xe + 30 * sens
    readonly property var route: Trajet.construire([...points.slice(4), [cx - 40 * sens, 300], [cx, 350]])
    readonly property real e: 0.5           // échelle du sapin
    property real d: 0
    property real sortie: 0
    property real retard: 0
    property bool plante: false
    property bool tombe: false
    property bool monte: false

    function placer(o, x, y, z, cap, rx = 0, rz = 0) { o.position = Qt.vector3d(x, y, z); o.eulerRotation = Qt.vector3d(rx, cap, rz) }
    function avancer(dt) {
        t += dt
        const fin = route.longueur, l = [a, b, c]
        lieu = { x: cx, y: 0, z: 350 }
        if (d < fin) {                          // ils arrivent au pas de course, le sapin sur l'épaule
            d = Math.min(fin, d + 205 * dt)
            if (d >= fin) t = 0
            for (let i = 0; i < 3; i++) {
                const s = Trajet.suivre(route, d - 10 - i * 62), y = sol.hauteur(s.x, s.z)
                l[i].joue("course", i === 2 ? "joie" : "effort"); l[i].cadence = 0.85
                placer(l[i], s.x, y, s.z, s.cap)
            }
            const p = Trajet.suivre(route, d - 41), yy = sol.hauteur(p.x, p.z), r = p.cap * Math.PI / 180
            sapin.position = Qt.vector3d(p.x - Math.sin(r) * 60, yy + 66 + Math.abs(Math.sin(t * 11)) * 4, p.z - Math.cos(r) * 60)
            sapin.eulerRotation = Qt.vector3d(90, p.cap, 0)
            etoile.position = Qt.vector3d(c.x, c.y + 90 + Math.sin(t * 11) * 4, c.z)
            c.corps.pose = {}
            for (const o of l) o.avancer(dt)
            return
        }
        // --- plantation ---
        const z = 350, dresse = Trajet.doux(t, 0.3, 1.3)
        const secousse = t > 1.3 && t < 1.7 ? Math.sin(t * 60) * 3 * (1.7 - t) : 0
        if (!monte && t > 2.6) { monte = true; sol.son("saut") }
        if (!plante && t > 1.25) { plante = true; sol.gerbe.eclater(18, cx, 0, z - 20, 190, 12) }
        // --- c monte sur les épaules de b ; a tient le sapin de l'autre côté… et pousse un peu trop ---
        const k = e / 0.56, h = 78, m1 = Trajet.doux(t, 1.4, 2.3), m2 = Trajet.doux(t, 2.6, 3.2), tangue = Math.sin(t * 3.7) * Trajet.doux(t, 3.0, 4.6)
        const pose = t > 5.9                       // l'étoile est posée
        const chute = t < 7.6 ? 0 : Math.min(1, Math.pow((t - 7.6) / 0.95, 2))
        const bx = cx - 62 * sens, bz = z + 22
        if (t < 10.4) {
            placer(a, bx + 128 * sens * m1, 0, bz + 10 + Math.sin(m1 * Math.PI) * 45, m1 < 1 ? 90 * sens : t < 8.4 ? -78 * sens : -40 * sens)
            if (t < 1.4) a.joue("guette", "joie"); else if (m1 < 1) a.joue("course", "joie")
            else if (t < 7.0) a.joue("charge", "effort", 0.35); else if (t < 8.4) a.joue("charge", "effort", 1)
            else a.joue(t < 9.4 ? "guette" : "nargue", "peur")
        }
        if (t < 7.75) {
            placer(b, bx + tangue * 5, 0, bz, 28 * sens, 0, -tangue * 4)
            placer(c, bx + tangue * 14 + 16 * sens * Trajet.doux(t, 4.6, 5.6) - 70 * sens * (1 - m2), h * m2 + Math.sin(m2 * Math.PI) * 42, bz, 50 * sens, 0, -tangue * 9)
            b.joue(m2 > 0.5 ? "porteHaut" : "guette", m2 > 0.5 ? "effort" : "joie")
            if (t < 5.0) c.joue(m2 < 0.9 ? "guette" : "porteHaut", Math.abs(tangue) > 0.7 ? "peur" : "effort")
            else if (t < 6.1) c.joue("porteHaut", "effort"); else c.joue(t < 7.3 ? "danse" : "chute", t < 7.3 ? "joie" : "peur")
        } else if (sortie === 0) {              // tout s'écroule
            for (const o of [b, c]) { o.joue("chute", "peur"); placer(o, o.x + 50 * sens * dt, Math.max(8, o.y - 260 * dt), o.z + 20 * dt, o.eulerRotation.y, -80 * Trajet.doux(t, 7.75, 8.3)) }
            if (!tombe && t > 8.5) { tombe = true; sol.son("casse"); sol.gerbe.eclater(34, cx - 60 * sens, 6, z + 16, 270, 16) }
        }
        // --- le sapin tombe sur eux, puis se relève sur leurs jambes ; a court derrière ---
        const releve = Trajet.doux(t, 10.4, 11.3)
        const couche = chute * 82 * (1 - releve)
        b.visible = c.visible = t < 8.6 || releve > 0.02
        if (t > 10.4) {
            const marche = Trajet.doux(t, 11.7, 12.4)
            if (t > 11.6) sortie += 210 * marche * dt
            const x = cx + sens * sortie, balance = Math.sin(t * 11) * 4 * marche
            sapin.position = Qt.vector3d(x, 30 * releve + Math.abs(Math.sin(t * 11)) * 6 * marche, z)
            sapin.eulerRotation = Qt.vector3d(0, sens * 14 * Math.sin(t * 2.2) * releve, sens * couche + balance)
            for (const [o, q] of [[b, -1], [c, 1]]) {      // on ne voit que leurs jambes sous les branches
                o.joue("course", "peur"); o.cadence = marche > 0.05 ? 0.95 : 0.0001
                placer(o, x + q * 19, 0, z + q * 6, 90 * sens * marche)
                o.scale = Qt.vector3d(0.4, 0.4, 0.4)
            }
            const poursuite = Trajet.doux(t, 12.9, 13.5)       // a comprend un peu tard
            const xs = bx + 128 * sens
            if (t < 11.7) { a.joue("surpris", "peur"); placer(a, xs + 40 * sens * releve, 0, bz + 40 * releve, -40 * sens) }
            else if (poursuite < 0.05) { a.joue("guette", "peur"); placer(a, xs + 40 * sens, 0, bz + 40, 60 * sens) }
            else { retard += 235 * poursuite * dt; a.joue("course", "peur"); a.cadence = 1.1; placer(a, xs + sens * (40 + retard), 0, bz + 40, 90 * sens) }
            etoile.position = Qt.vector3d(x - Math.sin((couche * sens + balance) * Math.PI / 180) * 150 * k, 30 * releve + 148 * k * Math.cos(couche * Math.PI / 180) + 6, z)
            if (Math.random() < dt * 9 * marche) sol.gerbe.eclater(1, x, 4, z, 90, 7)
        } else {
            sapin.position = Qt.vector3d(cx, 0, z - 12 + 12 * chute)
            sapin.eulerRotation = Qt.vector3d(90 * (1 - dresse), 0, sens * chute * 82 + secousse + (pose && chute === 0 ? Math.sin(t * 9) * 1.4 * Trajet.doux(t, 6.0, 7.5) : 0))
            const inc = (sens * chute * 82) * Math.PI / 180
            const q = Trajet.doux(t, 5.3, 5.9), tx = cx - Math.sin(inc) * 150 * k, ty = 154 * k * Math.cos(inc) + 4
            etoile.position = Qt.vector3d(c.x + (tx - c.x) * q, c.y + 90 + (ty - c.y - 90) * q, c.z + (z - 12 - c.z) * q)
        }
        etoile.eulerRotation = Qt.vector3d(0, t * 60, 0)
        for (const o of l) o.avancer(dt)
        if (Math.abs(a.x) > 1400 && Math.abs(cx + sens * sortie) > 1400) fini()
    }

    Lutin { id: a; couleur: "#C22A3A"; scale: Qt.vector3d(0.44, 0.44, 0.44) }
    Lutin { id: b; couleur: "#2E7D55"; bandana: "#C22A3A"; scale: Qt.vector3d(0.44, 0.44, 0.44) }
    Lutin { id: c; couleur: "#2F5FA8"; scale: Qt.vector3d(0.44, 0.44, 0.44) }
    SapinNeige { id: sapin; scale: Qt.vector3d(num.e, num.e, num.e); boules: num.plante }
    Node { id: etoile
        scale: Qt.vector3d(0.6, 0.6, 0.6)
        Repeater3D { model: 5; Trait { required property int index; eulerRotation.z: index * 72; points: [0, 4, 0, 0, 24, 0]; r: 9; bout: 1.6; teinte: "#FFD45E"; poli: 0.7 } }
        Boule { r: 11; teinte: "#FFD45E"; poli: 0.7 }
    }
}
