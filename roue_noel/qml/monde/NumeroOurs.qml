import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// L'ours arrive du fond en se dandinant, un pingouin sur le dos. Il s'assoit, bâille, renifle un flocon…
// et éternue si fort que le pingouin s'envole. Confus, il repart le chercher en glissant sur le ventre.
Numero {
    piste: Trajet.tirerPiste(1)             // pas à gauche : la roue cacherait le haut de la scène
    id: ours
    readonly property real xa: xe - 110 * sens           // où il s'assoit
    readonly property var marche: Trajet.construire([...points.slice(2), [xe - 60 * sens, 330], [xa, 372]])
    readonly property var fuite: Trajet.construire([[xa, 372], [xa + 190 * sens, 420], [xa + 550 * sens, 425], [xa + 1050 * sens, 410], [xa + 2700 * sens, 400]])
    property real d: 300                    // encore caché derrière les panneaux
    property real v: 0
    property string phase: "marche"
    property real depuis: 0
    property real cap: 0
    property var vol: null                  // pingouin éjecté
    property real pasTrace: 0

    function passer(p) { phase = p; depuis = 0 }
    function avancer(dt) {
        t += dt; depuis += dt
        let s, y = 0, pose = {}, tangage = 0, monte = 0
        const T = Trajet
        if (phase === "marche") {
            const reste = marche.longueur - d
            v = T.vers(v, Math.min(138, 26 + reste * 0.9), 2.5, dt); d += v * dt
            s = T.suivre(marche, d); cap = s.cap
            pose = { teteY: Math.sin(t * 0.9) * 26 }
            pasTrace += v * dt
            if (pasTrace > 34) { pasTrace = 0; const r = cap * Math.PI / 180, c = Math.floor(t * 2) % 2 ? 1 : -1; sol.traces.poser(s.x + Math.cos(r) * c * 15, sol.hauteur(s.x, s.z), s.z - Math.sin(r) * c * 15, cap, 17, 22) }
            if (reste < 4) passer("assis")
        } else if (phase === "fuite") {
            s = T.suivre(fuite, d)
            // trois poussées des pattes arrière, puis il file
            const pousse = Math.max(0, Math.sin(depuis * 4.2))
            v = Math.min(560, v + (depuis > 0.9 ? 60 + pousse * 420 : 0) * dt); d += v * dt
            cap = T.vers(cap, s.cap, 4, dt)
            const k = T.doux(depuis, 0.2, 0.9)
            pose = { y: -46 * k, tangage: 3 * Math.sin(depuis * 4.2) * k, ag: 84 * k, ad: 76 * k, agg: 0, adg: 0, rg: (-66 - pousse * 26) * k, rd: (-66 - pousse * 26) * k, rgg: pousse * 60, rdg: pousse * 60, teteZ: -4 + 6 * k, gueule: 0.55, queue: Math.sin(t * 16) * 30 }
            const r = cap * Math.PI / 180
            if (v > 60 && Math.random() < dt * 50) sol.gerbe.projeter(1, s.x + Math.sin(r) * 50, 2, s.z + Math.cos(r) * 50, Math.cos(r) * (Math.random() < 0.5 ? 1 : -1), 0.2, 150, 120, 11)
            pasTrace += v * dt; if (pasTrace > 24) { pasTrace = 0; sol.traces.poser(s.x, 0, s.z, s.cap, 50, 28) }
        } else {
            s = T.suivre(marche, marche.longueur)
            cap = T.vers(cap, phase === "reveil" ? 50 * sens : -14 * sens, 2.4, dt)
            const pose0 = { y: -30, tangage: 50, rg: 36, rd: 36, rgg: -14, rdg: -14, ag: -36, ad: -40, agg: 26, adg: 30, teteZ: -46, roulis: 0 }
            if (phase === "assis") {            // se laisse tomber sur les fesses, bâille, se gratte
                const k = T.doux(depuis, 0.5, 1.0)
                monte = depuis > 1.0 && depuis < 1.6 ? Math.sin((depuis - 1.0) / 0.6 * Math.PI) * 62 : 0
                if (depuis > 0.98 && depuis - dt <= 0.98) sol.gerbe.eclater(16, s.x, 2, s.z, 150, 13)
                pose = {}
                for (const c in pose0) pose[c] = pose0[c] * k
                const baille = T.doux(depuis, 2.0, 2.6) * (1 - T.doux(depuis, 3.5, 3.9)), gratte = T.doux(depuis, 4.2, 4.5) * (1 - T.doux(depuis, 5.9, 6.2))
                pose.gueule = baille; pose.teteZ += baille * 26; pose.teteY = 34 * gratte - 20 * (1 - gratte) * k
                pose.ad -= gratte * 34 + Math.sin(t * 24) * 11 * gratte; pose.adg += gratte * 66; pose.teteX = gratte * 16; pose.roulis = gratte * Math.sin(t * 24) * 2
                corps.yeux = 1 - baille * 0.9 - gratte * 0.6
                if (depuis > 6.6) passer("eternue")
            } else if (phase === "eternue") {   // un flocon sur le nez… aah… aaah… ATCHOUM
                Object.assign(pose, pose0)
                const inspire = T.doux(depuis, 1.0, 1.3) * 0.35 + T.doux(depuis, 1.6, 1.9) * 0.3 + T.doux(depuis, 2.2, 2.7) * 0.35, boum = depuis > 2.8
                flocon.visible = depuis < 2.8
                const b = boum ? Math.exp(-(depuis - 2.8) * 3.4) : 0
                pose.teteZ = -46 + (boum ? -52 * b : inspire * 62); pose.gueule = boum ? b : inspire * 0.7; pose.tangage = 50 + (boum ? -30 * b : inspire * 9); pose.teteY = -8
                corps.yeux = boum ? 0.1 + 1.3 * T.doux(depuis, 3.3, 3.6) : 1 - inspire * 0.92
                if (boum && !vol) {
                    sol.son("eternuement")
                    const n = nez.scenePosition
                    for (let i = 0; i < 34; i++) sol.gerbe.lancer(n.x, n.y, n.z, (Math.random() - 0.2) * 330 * sens, 60 + Math.random() * 190, 160 + Math.random() * 330, 5 + Math.random() * 9)
                    const o = pingouin.scenePosition
                    vol = { x: o.x, y: o.y, z: o.z, vx: 330 * sens, vy: 330, vz: 26, tour: 0, sol: false }
                }
                if (depuis > 5.0) passer("reveil")
            } else if (phase === "reveil") {    // cherche à gauche, à droite, se touche la tête : plus personne
                Object.assign(pose, pose0)
                const k = T.doux(depuis, 1.8, 2.5)
                for (const c of ["y", "tangage", "rg", "rd", "rgg", "rdg", "ag", "ad", "agg", "adg"]) pose[c] *= 1 - k
                pose.teteY = Math.sin(depuis * 3.4) * 62 * (1 - k); pose.teteZ = -46 * (1 - k)
                corps.yeux = 1.35
                if (depuis > 2.7) { passer("fuite"); d = 0; v = 0 }
            }
        }
        if (phase === "marche" || phase === "fuite") corps.yeux = 1
        y = sol.hauteur(s.x, s.z)
        ancre.position = Qt.vector3d(s.x, y + saut, s.z)
        ancre.eulerRotation = Qt.vector3d(0, cap - 90, phase === "marche" ? pente(s.x, s.z, cap) : 0)
        corps.pose = pose; corps.allure = phase === "marche" ? "trot" : "repos"; corps.t = phase === "marche" ? t * T.borner(v / 118, 0.3, 1) + 0 : t
        lieu = { x: s.x, y: y, z: s.z }
        animerPingouin(dt, monte)
        if (Math.abs(s.x) > 1550) fini()
    }
    function animerPingouin(dt, monte) {
        ami.t = t
        if (!vol) {                             // en équilibre sur le dos, puis sur la tête quand l'ours s'assoit
            const a = corps.a, r = a.tangage * Math.PI / 180, haut = Trajet.doux(a.tangage, 4, 40)
            const tourne = (x, y) => [-46 + x * Math.cos(r) - y * Math.sin(r), 62 + a.y + x * Math.sin(r) + y * Math.cos(r)]     // autour des hanches
            const dos = tourne(48, 62), tete = tourne(138, 54)
            const g = (a.tangage + a.teteZ + 90) * Math.PI / 180         // le sommet du crâne suit la tête
            tete[0] += Math.cos(g) * 26; tete[1] += Math.sin(g) * 26
            pingouin.position = Qt.vector3d(dos[0] + (tete[0] - dos[0]) * haut, dos[1] + (tete[1] - dos[1]) * haut + monte * 1.6, 0)
            pingouin.eulerRotation = Qt.vector3d(0, 72 - haut * 20, 0)
            const q = Math.sin(corps.t * 3.1)
            ami.expression = monte > 4 ? "peur" : phase === "eternue" && depuis > 1.6 ? "peur" : phase === "marche" ? "joie" : "neutre"
            ami.pose = { busteZ: -a.roulis * 3 + q * 6, gz: 66 + q * 26, dz: 66 - q * 26, jgz: 12, jdz: 12, jgx: monte > 4 ? Math.sin(t * 30) * 30 : -6, jdx: monte > 4 ? -Math.sin(t * 30) * 30 : -6, jgg: 14, jdg: 14, teteZ: -q * 7 }
            return
        }
        if (pingouin.parent !== ours) pingouin.parent = ours, pingouin.scale = Qt.vector3d(0.36, 0.36, 0.36)
        vol.tour += dt
        if (!vol.sol) {
            vol.vy -= 560 * dt
            if (vol.y <= 12 && vol.vy < 0) { vol.sol = true; vol.y = 12; sol.gerbe.eclater(16, vol.x, 2, vol.z, 170, 11) }
        } else { vol.vy = 0; vol.y = 12; vol.vx = Math.max(phase === "fuite" ? 200 : 0, Math.abs(vol.vx) - 60 * dt) * sens; if (Math.random() < dt * 24) sol.traces.poser(vol.x, 0, vol.z, 90, 26, 26) }
        vol.x += vol.vx * dt; vol.y += vol.vy * dt; vol.z += vol.vz * dt * (vol.sol ? 0.3 : 1)
        if (phase !== "fuite" && (vol.x - xa) * sens > 800) vol.x = xa + 800 * sens
        pingouin.position = Qt.vector3d(vol.x, Math.max(12, vol.y), vol.z)
        pingouin.eulerRotation = vol.sol ? Qt.vector3d(84, 90 * sens, 0) : Qt.vector3d(vol.tour * 420, 60 * sens, 0)
        ami.expression = vol.sol ? "sonne" : "peur"
        ami.pose = { gz: 80 + Math.sin(t * 20) * 24, dz: 80 - Math.sin(t * 20) * 24, jgx: 14 + Math.sin(t * 17) * 16, jdx: 14 - Math.sin(t * 17) * 16, jgg: 20, jdg: 20, teteX: -40, bouche: 1 }
    }

    Node {
        id: ancre
        scale: Qt.vector3d(0.78, 0.78, 0.78)
        Quadrupede { id: corps; espece: "ours"; vivant: false; echarpe: "#2F5FA8"; raideur: ours.phase === "eternue" ? 22 : 8 }
        Node {      // bout du nez, approximatif, pour l'éternuement et le flocon
            id: nez
            x: 74; y: 178; z: 0
            Boule { id: flocon; visible: false; x: 16; y: Math.max(0, 90 - ours.depuis * 90) + (ours.depuis > 1 ? 4 : 0); z: Math.sin(ours.t * 3) * 6 * Math.max(0, 1 - ours.depuis); r: 5; teinte: "#FFFFFF" }
        }
        Node {
            id: pingouin
            scale: Qt.vector3d(0.46, 0.46, 0.46)
            Perso { id: ami; vivant: false; raideur: 14; espece: "pingouin"; habille: false; chevilles: ours.vol ? 0 : 1 }
        }
    }
}
