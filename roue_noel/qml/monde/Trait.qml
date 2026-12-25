import QtQuick
import QtQuick3D
import Noel3D

// Tube arrondi : bras, bois, écharpes, patins…
Model {
    id: trait
    property color teinte: "white"
    property list<real> points
    property real r: 5
    property real bout: r
    property real poli: 0
    geometry: Tube { points: trait.points; debut: trait.r; fin: trait.bout }
    materials: PrincipledMaterial { baseColor: trait.teinte; roughness: 0.72 - 0.6 * trait.poli; specularAmount: 0.35 + trait.poli * 0.6 }
}
