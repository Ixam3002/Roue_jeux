import QtQuick
import QtQuick3D

// Neige projetée : des mottes lancées avec une vitesse, qui retombent sous l'effet de la gravité.
Node {
    id: gerbe
    property int nombre: 54
    property int suivante: 0
    property var mottes: []
    Component.onCompleted: { for (let i = 0; i < nombre; i++) mottes.push({ v: 0, x: 0, y: -99, z: 0, vx: 0, vy: 0, vz: 0, r: 0, sol: 0 }) }

    function lancer(x, y, z, vx, vy, vz, r) {
        mottes[suivante] = { v: 1, x: x, y: y, z: z, vx: vx, vy: vy, vz: vz, r: r, sol: y }
        suivante = (suivante + 1) % nombre
    }
    // `n` mottes dans la direction (dx, dz), dispersées
    function projeter(n, x, y, z, dx, dz, force, hauteur, r) {
        for (let i = 0; i < n; i++) {
            const f = force * (0.45 + Math.random() * 0.75), a = (Math.random() - 0.5) * 0.9
            lancer(x + (Math.random() - 0.5) * 26, y + 3, z + (Math.random() - 0.5) * 26, (dx * Math.cos(a) - dz * Math.sin(a)) * f, hauteur * (0.4 + Math.random() * 0.8), (dz * Math.cos(a) + dx * Math.sin(a)) * f, r * (0.5 + Math.random()))
        }
    }
    function eclater(n, x, y, z, force, r) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.283; projeter(1, x, y, z, Math.cos(a), Math.sin(a), force, force * 1.1, r) } }
    function avancer(dt) {
        for (let i = 0; i < nombre; i++) {
            const m = mottes[i], o = boules.objectAt(i)
            if (!o || m.v <= 0 && !o.visible) continue
            m.v -= dt * 0.95; m.vy -= 620 * dt
            m.x += m.vx * dt; m.y += m.vy * dt; m.z += m.vz * dt
            m.vx *= 1 - 0.9 * dt; m.vz *= 1 - 0.9 * dt
            if (m.y < m.sol) { m.y = m.sol; m.vx *= 0.7; m.vz *= 0.7; m.vy = 0 }
            const s = m.r * Math.min(1, m.v * 2.6) / 50
            o.visible = m.v > 0
            o.position = Qt.vector3d(m.x, m.y, m.z); o.scale = Qt.vector3d(s, s * 0.85, s)
        }
    }
    Repeater3D { id: boules; model: gerbe.nombre; Boule { visible: false; castsShadows: false; teinte: "#FBFDFF" } }
}
