import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Un lutin roule une boule de neige. Elle grossit, la pente l'emporte… et lui avec.
Numero {
    id: num
    readonly property var route: Trajet.construire([...points, [xe + 60 * sens, 330], [xe + 130 * sens, 392]])
    readonly property real depart: Trajet.distanceDe(route, points[3][0], points[3][1]) - 170     // caché derrière les panneaux
    readonly property real emporte: Trajet.distanceDe(route, points[5][0], points[5][1]) + 60
    property real d: depart
    property real v: 60
    property real r: 13
    property real roule: 0                  // rotation de la boule, en degrés
    property string phase: "pousse"
    property real depuis: 0
    property real pasTrace: 0

    function passer(p) { phase = p; depuis = 0 }
    function avancer(dt) {
        t += dt; depuis += dt
        const s = Trajet.suivre(route, d), y = sol.hauteur(s.x, s.z), a = s.cap * Math.PI / 180, dx = Math.sin(a), dz = Math.cos(a)
        lieu = { x: s.x, y: y, z: s.z }
        if (phase === "pousse" || phase === "roule") {
            const pentu = -pente(s.x, s.z, s.cap)
            if (phase === "pousse") v = Trajet.vers(v, 118 + Trajet.doux(d, emporte - 260, emporte) * 150, 2, dt)
            else v = Trajet.borner(v + (150 + pentu * 6) * dt, 0, 480)
            d += v * dt
            r = 13 + 50 * Math.pow(Trajet.borner((d - depart) / (route.longueur - depart), 0, 1), 0.8)
            roule += v * dt / r * 57.3
            boule.visible = true
            boule.position = Qt.vector3d(s.x, y + r * 0.93 + Math.abs(Math.sin(d * 0.03)) * (phase === "roule" ? 5 : 0) + saut, s.z)
            boule.eulerRotation = Qt.vector3d(0, s.cap, 0)
            pasTrace += v * dt; if (pasTrace > 17) { pasTrace = 0; sol.traces.poser(s.x, y, s.z, s.cap, r * 1.3, 20, pente(s.x, s.z, s.cap)) }
        }
        if (phase === "pousse") {
            const panique = Trajet.doux(d, emporte - 240, emporte - 40)
            lutin.position = Qt.vector3d(s.x - dx * (r + 25), y + saut, s.z - dz * (r + 25))
            lutin.eulerRotation = Qt.vector3d(-pente(s.x, s.z, s.cap), s.cap, 0)
            lutin.cadence = v / 105
            lutin.joue(panique > 0.5 ? "course" : "charge", panique > 0.4 ? "peur" : "effort", panique > 0.5 ? 1 : 0.9)
            if (d > emporte) { passer("roule"); sol.gerbe.eclater(10, s.x, y, s.z, 130, 9) }
        } else if (phase === "roule") {         // pris dans la boule : on voit passer la tête, puis les pieds
            const g = roule * Math.PI / 180, e = r * 0.42
            // le lutin est planté dans la boule, axe perpendiculaire à la marche, et tourne avec elle
            const haut = Math.cos(g) * e, avant = Math.sin(g) * e
            lutin.position = Qt.vector3d(s.x + dx * avant, y + r * 0.93 + haut, s.z + dz * avant)
            lutin.eulerRotation = Qt.vector3d(roule, s.cap, 0)
            lutin.chevilles = 0
            lutin.joue("chute", "peur")
            if (Math.random() < dt * 34) sol.gerbe.projeter(1, s.x - dx * r, y, s.z - dz * r, -dx, -dz, 120, 130, 9)
            if (d >= route.longueur - 4) {      // BOUM
                sol.son("boule_neige"); passer("boum"); boule.visible = false
                sol.gerbe.eclater(30, s.x, y + 25, s.z, 250, 21); sol.gerbe.projeter(16, s.x, y + 30, s.z, 0, 1, 330, 210, 17)
            }
        } else {
            lutin.chevilles = Trajet.vers(lutin.chevilles, 1, 8, dt)
            const k = Trajet.doux(depuis, 0, 0.35), x = s.x, z = s.z
            let cap = 0
            tas.visible = true
            if (phase === "boum") {
                lutin.joue("sonne", "sonne")
                if (depuis > 2.7) passer("secoue")
            } else if (phase === "secoue") {
                lutin.joue("secoue", "effort")
                if (Math.random() < dt * 60) sol.gerbe.eclater(1, x, y + 50, z, 150, 6)
                if (depuis > 0.9) { tas.visible = false; passer("salut") }
            } else if (phase === "salut") {
                lutin.joue("salut", "joie")
                if (depuis > 2.7) passer("sort")
            } else {                            // repart en courant se cacher au loin
                const f = Trajet.doux(depuis, 0, 0.4)
                v = 290; recul += v * dt
                cap = 180 * f
                lutin.joue("course", "joie")
                if (recul > 1500) fini()
            }
            if (phase !== "secoue" && phase !== "boum") tas.visible = false
            const f = Trajet.suivre(route, route.longueur - recul)
            lutin.position = Qt.vector3d(f.x, sol.hauteur(f.x, f.z) + saut, f.z)
            lutin.eulerRotation = Qt.vector3d(0, phase === "sort" ? cap + (f.cap) * Trajet.doux(recul, 20, 120) : 0, 0)
            tas.position = Qt.vector3d(x, y + (phase === "boum" ? 84 : 102) * k, z + 2)
        }
        lutin.avancer(dt)
    }
    property real recul: 0

    Node { id: boule
        visible: false
        Node { eulerRotation.x: num.roule; scale: Qt.vector3d(num.r / 50, num.r / 50, num.r / 50)
            Boule { r: 50; teinte: "#F3F7FD" }
            Repeater3D { model: 11; Boule { required property int index; readonly property real a: index * 2.4; readonly property real h: 1 - 2 * (index + 0.5) / 11
                x: Math.cos(a) * Math.sqrt(1 - h * h) * 40; z: Math.sin(a) * Math.sqrt(1 - h * h) * 40; y: h * 40; r: 15; teinte: index % 3 ? "#EAF0FA" : "#DDE6F4" } } }
    }
    Lutin { id: lutin; couleur: "#C22A3A" }
    Boule { id: tas; visible: false; rx: 17; ry: 9; rz: 16; teinte: "#FFFFFF" }
}
