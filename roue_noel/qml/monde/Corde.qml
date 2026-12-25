import QtQuick
import QtQuick3D

// Cylindre tendu entre deux points qui bougent.
Model {
    property vector3d de: Qt.vector3d(0, 0, 0)
    property vector3d a: Qt.vector3d(0, 1, 0)
    property real r: 2
    property color teinte: "#6E4630"
    readonly property vector3d v: a.minus(de)
    source: "#Cylinder"
    position: de.plus(v.times(0.5))
    scale: Qt.vector3d(r / 50, v.length() / 100, r / 50)
    rotation: {                 // de l'axe Y vers la direction v
        const u = v.normalized(), y = Qt.vector3d(0, 1, 0), axe = y.crossProduct(u), w = 1 + y.dotProduct(u)
        return w < 1e-4 ? Qt.quaternion(0, 1, 0, 0) : Qt.quaternion(w, axe.x, axe.y, axe.z).normalized()
    }
    materials: PrincipledMaterial { baseColor: teinte; roughness: 0.8 }
}
