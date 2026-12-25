import QtQuick
import QtQuick3D

// Sphère ou ellipsoïde : rx, ry, rz sont les rayons.
Model {
    property color teinte: "white"
    property real r: 10
    property real rx: r
    property real ry: r
    property real rz: r
    property real poli: 0
    source: "#Sphere"
    scale: Qt.vector3d(rx / 50, ry / 50, rz / 50)
    materials: PrincipledMaterial { baseColor: teinte; roughness: 0.72 - 0.6 * poli; specularAmount: 0.35 + poli * 0.6 }
}
