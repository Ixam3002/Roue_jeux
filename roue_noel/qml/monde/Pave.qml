import QtQuick
import QtQuick3D
import Noel3D

Model {
    id: pave
    property color teinte: "white"
    property real l: 10
    property real h: 10
    property real p: 10
    property real r: 3
    property real poli: 0
    property color lueur: "black"
    geometry: Bloc { largeur: pave.l; hauteur: pave.h; profondeur: pave.p; rayon: pave.r }
    materials: PrincipledMaterial { baseColor: pave.teinte; roughness: 0.72 - 0.6 * pave.poli; specularAmount: 0.35 + pave.poli * 0.6; emissiveFactor: Qt.vector3d(pave.lueur.r, pave.lueur.g, pave.lueur.b) }
}
