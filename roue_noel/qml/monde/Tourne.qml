import QtQuick
import QtQuick3D
import Noel3D

// Volume de révolution à partir d'un profil [rayon, hauteur, …] ; `anneau` : [rayon, épaisseur].
Model {
    id: tourne
    property color teinte: "white"
    property list<real> profil
    property list<real> anneau
    property bool lisse: true
    property real poli: 0
    function boudin(R, e) {
        const p = []
        for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI * 2 - Math.PI / 2; p.push(R + e * Math.cos(a), e * Math.sin(a)) }
        return p
    }
    geometry: Revolution { profil: tourne.anneau.length ? tourne.boudin(tourne.anneau[0], tourne.anneau[1]) : tourne.profil; lisse: tourne.lisse }
    materials: PrincipledMaterial { baseColor: tourne.teinte; roughness: 0.72 - 0.6 * tourne.poli; specularAmount: 0.35 + tourne.poli * 0.6 }
}
