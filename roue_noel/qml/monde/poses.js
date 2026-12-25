.pragma library
// Mouvements des lutins : chaque fonction renvoie une pose de Perso.qml pour l'instant t (en secondes).

const s = Math.sin, c = Math.cos

function course(t, elan = 1) {              // foulée ample, genoux hauts, coudes au corps
    const w = 11.5, q = s(t * w), r = c(t * w)
    return { y: Math.abs(r) * 9 * elan - 3, busteX: 15 + 6 * elan, busteY: q * 13, busteZ: 0, teteY: -q * 9, teteX: -10, teteZ: 0,
        jgx: q * 52 - 14, jdx: -q * 52 - 14, jgg: 14 + Math.max(0, -r) * 92, jdg: 14 + Math.max(0, r) * 92,
        gx: -q * 58, dx: q * 58, gz: 12, dz: 12, gc: -82, dc: -82, gcz: 0, dcz: 0, pointe: q * 16 - 12 }
}
function charge(t, fort = 1) {              // pousse quelque chose devant lui, arc-bouté
    const p = course(t * 0.62, 0.3)
    return Object.assign(p, { busteX: 34 * fort, gx: -112, dx: -112, gz: 7, dz: 7, gc: -12, dc: -12, teteX: -24, busteY: s(t * 7) * 5 })
}
function guette(t) {                        // main en visière, à gauche, à droite
    const v = s(t * 1.9)
    return { y: -7, busteX: 11, busteY: v * 24, teteY: v * 34, dx: -112, dz: 24, dc: -88, dcz: 0, gx: 12, gz: 26, gc: -58, jgx: -22, jdx: -16, jgg: 32, jdg: 28, pointe: -v * 18 }
}
function rit(t) {                           // plié en deux, se tape la cuisse, montre du doigt
    const h = Math.abs(s(t * 8.5)), montre = s(t * 1.3) > 0.1
    return { y: -7 - h * 5, busteX: 24 - h * 30, busteZ: s(t * 2.1) * 6, teteX: -6 - h * 16, teteZ: s(t * 4.2) * 9, bouche: 0.6 + h * 0.4,
        gx: -30, gz: -8, gc: -78, dx: montre ? -84 : -20 - h * 24, dz: montre ? 12 : 16, dc: montre ? -2 : -30, jgx: -14 - h * 10, jdx: -10, jgg: 26 + h * 14, jdg: 22, pointe: s(t * 17) * 22 }
}
function danse(t) {                         // déhanché de la victoire
    const q = s(t * 6.4), d = Math.abs(q)
    return { y: d * 10 - 5, busteZ: q * 15, busteY: s(t * 3.2) * 22, teteZ: -q * 17, teteX: -6, gx: -22, dx: -22, gz: 96 + q * 52, dz: 96 - q * 52, gc: -18, dc: -18, gcz: 40, dcz: 40,
        jgx: -26 * Math.max(0, q), jdx: -26 * Math.max(0, -q), jgg: 46 * Math.max(0, q), jdg: 46 * Math.max(0, -q), jgz: 6, jdz: 6, bouche: 0.5, pointe: q * 34 }
}
function nargue(t) {                        // pied de nez, une jambe en l'air
    const q = s(t * 13)
    return { y: -2, busteX: 7, busteZ: s(t * 3) * 7, teteX: -4, teteZ: 12 + q * 3, gx: -96, gz: -20, gc: -62, dx: -96, dz: -18, dc: -50, dcz: q * 16, gcz: q * 16, jdx: -44 + s(t * 6) * 20, jdg: 52, bouche: 0.7, pointe: q * 14 }
}
function secoue(t) {                        // s'ébroue
    const q = s(t * 46)
    return { busteY: q * 22, teteY: -q * 34, gz: 44 + Math.abs(q) * 30, dz: 44 + Math.abs(q) * 30, jgx: -9, jdx: -9, jgg: 17, jdg: 17, pointe: -q * 46 }
}
function sonne(t) {                         // assis, la tête qui tourne
    return { y: -38, busteX: 7, busteZ: s(t * 2.6) * 9, teteX: 6 + c(t * 3.4) * 13, teteZ: s(t * 3.4) * 19, gx: 26, dx: 26, gz: 34, dz: 34, gc: -8, dc: -8, jgx: -82, jdx: -80, jgz: 20, jdz: 20, jgg: 7, jdg: 12, pointe: s(t * 3.4) * 30 }
}
function tire(t, k) {                       // k : 0 → 1, force de la traction ; tout son poids en arrière
    const q = s(t * 21) * k
    return { y: -13 - 7 * k, busteX: -22 - 24 * k, busteZ: q * 3, teteX: 22 + 14 * k, teteZ: q * 5, gx: -92 - 8 * k, dx: -92 - 8 * k, gz: -6, dz: -6, gc: -4, dc: -4, jgx: -54, jgg: 38 - 20 * k, jdx: -34 - 10 * k, jdg: 62 - 34 * k, bouche: 0.2 + 0.4 * k }
}
function pendu(t, ballant) {                // accroché par les mains
    return { busteX: 0, gz: 171, dz: 171, gx: 0, dx: 0, gc: 0, dc: 0, gcz: 5, dcz: 5, teteX: -16, jgx: ballant * 0.7 + s(t * 7) * 16, jdx: ballant * 0.7 - s(t * 7) * 16, jgg: 22 + s(t * 7) * 18, jdg: 22 - s(t * 7) * 18, jgz: 4, jdz: 4, pointe: -ballant }
}
function electrocute(t) {                   // étoile de mer parcourue de décharges
    const r = () => (Math.random() - 0.5) * 30
    return { y: 5 + Math.random() * 4, busteZ: r() * 0.5, busteX: r() * 0.4, teteZ: r(), teteX: -8, gz: 104 + r(), dz: 104 + r(), gx: r(), dx: r(), gc: 0, dc: 0, gcz: r(), dcz: r(), jgz: 24 + r() * 0.5, jdz: 24 + r() * 0.5, jgx: r(), jdx: r(), jgg: 4, jdg: 4, bouche: 1, pointe: -64 + r() }
}
function vise(k) {                          // k : 0 → 1, armement ; > 1 : le bras part
    if (k <= 1) return { y: -5 * k, busteY: -44 * k, busteX: -13 * k, busteZ: -7 * k, teteY: 34 * k, dx: 44 * k, dz: 20 + 98 * k, dc: -20, dcz: 62 * k, gx: -82 * k, gz: 16, gc: -8, jgx: -52 * k, jgg: 46 * k, jdx: 12 * k, jdg: 16 * k }
    const l = Math.min(1, (k - 1) * 2.4)
    return { y: -9 * l, busteY: 40 * l - 10, busteX: 30 * l, dx: -108 * l, dz: 34, dc: -6, dcz: 0, gx: 34, gz: 30, gc: -36, jgx: -30, jgg: 40, jdx: 30, jdg: 22, teteY: -22 * l, teteX: -12 }
}
function ramasse(t) {                       // accroupi, tasse une boule entre ses mains
    const q = s(t * 12)
    return { y: -21, busteX: 38, gx: -66 + q * 9, dx: -66 - q * 9, gz: -4, dz: -4, gc: -38, dc: -38, jgx: -84, jdx: -76, jgg: 118, jdg: 112, teteX: -4 }
}
function porteHaut(t) {                     // une grosse charge à bout de bras
    const q = s(t * 5)
    return { y: -6 + Math.abs(q) * 2, busteX: -5, busteZ: q * 6, gz: 154, dz: 154, gx: -8, dx: -8, gc: 0, dc: 0, gcz: 10, dcz: 10, teteX: -20, jgx: -14, jdx: -10, jgg: 24, jdg: 20, jgz: 7, jdz: 7 }
}
function chute(t) {                         // en l'air, tout part dans tous les sens
    return { busteX: -20, gz: 118 + s(t * 23) * 26, dz: 118 - s(t * 21) * 26, gx: s(t * 19) * 40, dx: -s(t * 19) * 40, jgx: -46 + s(t * 17) * 26, jdx: -46 - s(t * 17) * 26, jgg: 40, jdg: 40, teteX: -26, bouche: 1, pointe: 40 }
}
function surpris(t) {                       // recule, les mains devant la bouche
    return { y: -4, busteX: -13, gx: -88, dx: -88, gz: -12, dz: -12, gc: -76, dc: -76, teteX: -8, teteZ: s(t * 20) * 3, jgx: -16, jgg: 20, jdx: 12, jdg: 10, pointe: -28, bouche: 1 }
}
function salut(t) {                         // révérence d'artiste
    const k = Math.max(0, s(t * 2.4))
    return { y: -5 * k, busteX: 58 * k, teteX: 14 * k, gx: 34 * k, gz: 26 + 40 * k, dx: -42 * k, dz: 14 + 30 * k, dc: -58 * k, jgx: -16 * k, jgg: 20 * k, jdx: 16 * k, jdg: 12 * k, pointe: 34 * k }
}
