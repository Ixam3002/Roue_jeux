import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Bataille de boules de neige entre un lutin rouge (devant) et un vert (au fond, derrière son muret).
// L'écran prend la dernière.
Numero {
    id: num
    readonly property var devant: [[-140, -320, 395][piste], 385]
    readonly property var fond: [[25, -585, 560][piste], -40]
    property real capRouge: 0
    property int etape: 0                   // avancement du scénario
    property var balles: []                 // en vol
    property real fuite: 0

    function balle(de, a, duree, r, effet) { balles.push({ de: de, a: a, t: 0, d: duree, r: r, effet: effet, h: 60 + r * 3 }) }
    function touche(n, x, y, z, force, r) { sol.gerbe.eclater(n, x, y, z, force, r); sol.son("boule_neige") }
    function a_(instant, n, action) { if (etape === n && t >= instant) { etape++; action() } }
    function avancer(dt) {
        t += dt
        const A = devant, B = fond, versB = Math.atan2(B[0] - A[0], B[1] - A[1]) * 180 / Math.PI, versA = versB + 180, profil = B[0] > A[0] ? 72 : -72
        lieu = { x: A[0], y: 0, z: A[1] }
        const k1 = Trajet.doux(t, 0, 1.7), k2 = Trajet.doux(t, 1.1, 1.7)      // le vert était caché sous la neige
        muret.position = Qt.vector3d(B[0], -48 * (1 - Trajet.doux(t, 0.9, 1.9)), B[1] + 34)      // sort de la neige
        let xa = A[0] + (-1060 * sens - A[0]) * (1 - k1), za = A[1], ya = 0, capA = versB, xb = B[0], zb = B[1], yb = -130 * (1 - k2), capB = versA
        rouge.chevilles = 1; let basculeA = 0, basculeB = 0
        // rouge
        if (t < 1.7) { rouge.joue("course", "joie"); capA = 90 * sens }
        else if (t < 2.5) { rouge.joue("ramasse", "effort"); capA = profil }
        else if (t < 3.5) rouge.joue("vise", "fier", (t - 2.5) / 0.7)
        else if (t < 5.35) { rouge.joue(t < 4.2 ? "guette" : "nargue", "joie"); capA = profil }
        else if (t < 5.75) { basculeA = -88 * Trajet.doux(t, 5.35, 5.7); rouge.joue("chute", "peur"); rouge.chevilles = 0; capA = profil }
        else if (t < 7.4) { basculeA = -88 * (1 - Trajet.doux(t, 5.9, 6.4)); rouge.joue("sonne", "sonne"); capA = profil * 0.5 }
        else if (t < 8.0) { rouge.joue("secoue", "effort"); capA = profil * 0.5 }
        else if (t < 9.6) { rouge.joue("ramasse", "effort"); capA = profil }
        else if (t < 10.8) { rouge.joue("porteHaut", "effort"); capA = profil }
        else if (t < 11.0) rouge.joue("porteHaut", "effort")
        else if (t < 11.4) rouge.joue("vise", "effort", 1.5)
        else if (t < 14.2) { rouge.joue("danse", "joie"); capA = versB * (1 - Trajet.doux(t, 11.7, 12.2)) }
        else if (t < 15.2) { rouge.joue("ramasse", "joie"); capA = 30 * sens }                // se baisse pile au bon moment
        else if (t < 16.6) { rouge.joue("guette", "peur"); capA = 0 }
        else { rouge.joue("course", "peur"); capA = 90 * sens; fuite += 330 * dt; xa += fuite * sens }
        // vert
        if (t < 1.9) { vert.joue("chute", "joie"); capB = 0 }
        else if (t < 3.6) vert.joue(t < 2.7 ? "guette" : "ramasse", "joie")                   // plonge derrière le muret
        else if (t < 4.3) vert.joue("nargue", "joie")
        else if (t < 5.3) vert.joue("vise", "effort", (t - 4.3) / 0.62)
        else if (t < 10.2) vert.joue(t < 8.6 ? "rit" : "guette", t < 8.6 ? "joie" : "peur")
        else if (t < 11.75) vert.joue("chute", "peur")
        else if (t < 13.0) { yb = -12; basculeB = -120 * Trajet.doux(t, 11.75, 12.05); vert.joue("chute", "sonne") }     // seules les jambes dépassent
        else if (t < 13.9) { basculeB = -120 * (1 - Trajet.doux(t, 13.0, 13.4)); vert.joue("secoue", "effort") }
        else if (t < 15.0) vert.joue("vise", "effort", (t - 13.9) / 0.6)
        else if (t < 16.6) vert.joue("rit", "joie")
        else { vert.joue("course", "joie"); capB = Math.atan2(sens, 0.55) * 180 / Math.PI; xb += fuite * 0.95 * sens; zb += Math.min(fuite * 0.6, 330) }

        capRouge = t < 0.1 ? capA : Trajet.vers(capRouge, capA, 13, dt); capA = capRouge
        poser(rouge, xa, ya + saut, za, capA, basculeA); poser(vert, xb, sol.hauteur(xb, zb) + yb, zb, capB, basculeB)
        enMains.visible = t > 9.3 && t < 11.05
        const taille = Trajet.doux(t, 8.2, 9.6) * 21
        enMains.position = Qt.vector3d(xa, t < 9.6 ? 14 : 14 + 118 * Trajet.doux(t, 9.6, 9.95), za + 4); enMains.scale = Qt.vector3d(taille / 50, taille / 50, taille / 50)
        if (t > 8.2 && t <= 9.6) enMains.visible = true

        const main = [xa, 74, za], bouge = [xb, 70, zb]
        a_(1.15, 0, () => sol.gerbe.eclater(16, B[0], 0, B[1], 170, 11))
        a_(3.22, 1, () => balle(main, [B[0] + 26, 22, B[1] - 60], 0.62, 6, () => touche(7, B[0] + 26, 0, B[1] - 60, 110, 7)))
        a_(4.94, 2, () => balle(bouge, [A[0], 82, A[1]], 0.42, 6.5, () => touche(11, A[0], 70, A[1] + 8, 150, 7)))
        a_(11.05, 3, () => balle([A[0], 132, A[1]], [B[0], 40, B[1]], 0.72, 21, () => { touche(26, B[0], 24, B[1], 230, 15); muret.visible = false }))
        a_(14.52, 4, () => balle(bouge, [A[0], 250, 1500], 0.75, 7.5, () => sol.ecran()))     // ratée… pour l'écran
        for (const b of balles) b.t += dt
        balles.filter(b => b.t >= b.d).forEach(b => b.effet())
        balles = balles.filter(b => b.t < b.d)
        for (let i = 0; i < 3; i++) {
            const o = volantes.objectAt(i), b = balles[i]
            if (!o) continue
            o.visible = b !== undefined
            if (b) { const f = b.t / b.d; o.position = Qt.vector3d(b.de[0] + (b.a[0] - b.de[0]) * f, b.de[1] + (b.a[1] - b.de[1]) * f + Math.sin(f * Math.PI) * b.h, b.de[2] + (b.a[2] - b.de[2]) * f); o.scale = Qt.vector3d(b.r / 50, b.r / 50, b.r / 50) }
        }
        rouge.avancer(dt); vert.avancer(dt)
        if (fuite > 1900) fini()
    }
    function poser(o, x, y, z, cap, bascule) { o.position = Qt.vector3d(x, y + Math.abs(Math.sin(bascule * Math.PI / 180)) * 14, z); o.eulerRotation = Qt.vector3d(bascule, cap, 0) }

    Lutin { id: rouge; couleur: "#C22A3A" }
    Lutin { id: vert; couleur: "#2E7D55"; bandana: "#C22A3A" }
    Node { id: muret
        Repeater3D { model: 7; Boule { required property int index; x: (index < 4 ? index - 1.5 : index - 5) * 26; y: index < 4 ? 9 : 25; r: 15; ry: 12; teinte: index % 2 ? "#F3F7FD" : "#E6EEF9" } } }
    Boule { id: enMains; visible: false; teinte: "#F3F7FD" }
    Repeater3D { id: volantes; model: 3; Boule { visible: false; teinte: "#FFFFFF" } }
}
