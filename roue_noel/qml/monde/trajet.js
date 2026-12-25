.pragma library
// Trajectoires lisses en 3D, parcourues à distance constante.

function construire(points) {               // points : [x, z] ou [x, y, z]
    const p = points.map(q => q.length === 2 ? [q[0], 0, q[1]] : q)
    const e = [p[0], ...p, p[p.length - 1]], l = []
    for (let i = 1; i < e.length - 2; i++) {
        for (let k = 0; k < 24; k++) {
            const t = k / 24
            l.push([0, 1, 2].map(c => 0.5 * (2 * e[i][c] + (e[i + 1][c] - e[i - 1][c]) * t + (2 * e[i - 1][c] - 5 * e[i][c] + 4 * e[i + 1][c] - e[i + 2][c]) * t * t + (3 * e[i][c] - e[i - 1][c] - 3 * e[i + 1][c] + e[i + 2][c]) * t * t * t)))
        }
    }
    l.push(p[p.length - 1])
    const d = [0]
    for (let i = 1; i < l.length; i++) d.push(d[i - 1] + Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1], l[i][2] - l[i - 1][2]))
    return { points: l, distances: d, longueur: d[d.length - 1] }
}

function lieu(tr, d) {                      // position, prolongée tout droit au-delà des bouts
    const n = tr.points.length
    let a = 0, b = n - 1
    if (d >= tr.longueur) a = n - 2
    else if (d > 0) { while (b - a > 1) { const m = (a + b) >> 1; if (tr.distances[m] <= d) a = m; else b = m } }
    const f = (d - tr.distances[a]) / Math.max(1e-6, tr.distances[a + 1] - tr.distances[a])
    return [0, 1, 2].map(c => tr.points[a][c] + (tr.points[a + 1][c] - tr.points[a][c]) * f)
}

// cap : rotation Y d'un personnage qui regarde vers +z ; virage : degrés par unité ; pente : degrés (montée > 0)
function suivre(tr, d) {
    const p = lieu(tr, d), q = lieu(tr, d + 6), o = lieu(tr, d - 6), s = lieu(tr, d + 40), r = lieu(tr, d - 40)
    const cap = Math.atan2(q[0] - o[0], q[2] - o[2]) * 180 / Math.PI
    let v = Math.atan2(s[0] - p[0], s[2] - p[2]) - Math.atan2(p[0] - r[0], p[2] - r[2])
    v = Math.atan2(Math.sin(v), Math.cos(v)) * 180 / Math.PI / 40
    const plat = Math.hypot(q[0] - o[0], q[2] - o[2])
    return { x: p[0], y: p[1], z: p[2], cap: cap, virage: v, pente: Math.atan2(q[1] - o[1], plat) * 180 / Math.PI }
}

function borner(v, a, b) { return Math.max(a, Math.min(b, v)) }
function doux(v, a, b) { const t = borner((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t) }     // 0 → 1 entre a et b
function vers(v, cible, vitesse, dt) { return v + (cible - v) * (1 - Math.exp(-vitesse * dt)) }

// Trois pistes dégagées (aucun sapin, aucune maison) qui descendent du fond jusqu'à nous.
const PISTES = [
    [[430, -1900], [170, -1560], [420, -1240], [40, -930], [310, -640], [0, -330], [90, -20], [-60, 190]],
    [[-1250, -1850], [-820, -1560], [-1080, -1240], [-620, -930], [-860, -640], [-520, -330], [-600, -20], [-470, 190]],
    [[1500, -1850], [1080, -1560], [1250, -1240], [760, -930], [930, -640], [520, -330], [560, -20], [520, 190]]
]
let derniere = -1
function tirerPiste(sauf = -1) {            // jamais deux fois la même de suite ; `sauf` : piste à éviter
    const libres = PISTES.map((_, i) => i).filter(i => i !== derniere && i !== sauf)
    derniere = libres[Math.floor(Math.random() * libres.length)]
    return derniere
}
function surUnePiste(x, z, marge) {
    for (const p of PISTES) {
        for (let i = 1; i < p.length; i++) {
            const a = p[i - 1], b = p[i], dx = b[0] - a[0], dz = b[1] - a[1]
            const t = borner(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1)
            if (Math.hypot(a[0] + dx * t - x, a[1] + dz * t - z) < marge) return true
        }
    }
    return false
}
function distanceDe(tr, x, z) {             // distance parcourue au point du trajet le plus proche de (x, z)
    let m = 1e9, d = 0
    tr.points.forEach((p, i) => { const e = Math.hypot(p[0] - x, p[2] - z); if (e < m) { m = e; d = tr.distances[i] } })
    return d
}
