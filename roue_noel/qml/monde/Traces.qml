import QtQuick
import QtQuick3D

// Empreintes laissées dans la neige ; les plus anciennes s'effacent.
Node {
    id: traces
    property int nombre: 130
    property int suivante: 0
    property color teinte: "#8FA8D2"
    property real age: 0
    function poser(x, y, z, cap, largeur, longueur, pente = 0) {
        const o = marques.objectAt(suivante)
        if (!o) return
        o.position = Qt.vector3d(x, y + 0.7, z); o.eulerRotation = Qt.vector3d(-pente, cap, 0)
        o.scale = Qt.vector3d(largeur / 100, 0.004, longueur / 100); o.naissance = age; o.visible = true
        suivante = (suivante + 1) % nombre
    }
    function avancer(dt) { age += dt }
    function effacer() { for (let i = 0; i < nombre; i++) { const o = marques.objectAt(i); if (o) o.visible = false } }
    Repeater3D {
        id: marques
        model: traces.nombre
        Model {
            property real naissance: 0
            visible: false; castsShadows: false; receivesShadows: false; source: "#Cube"
            opacity: Math.max(0, 0.62 - (traces.age - naissance) * 0.055)
            materials: PrincipledMaterial { baseColor: traces.teinte; roughness: 1; specularAmount: 0; lighting: PrincipledMaterial.NoLighting }
        }
    }
}
