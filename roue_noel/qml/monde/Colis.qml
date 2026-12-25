import QtQuick
import QtQuick3D

// Paquet cadeau.
Node {
    id: colis
    property color papier: "#C22A3A"
    property color ruban: "#E9C46A"
    property real c: 40
    Pave { y: colis.c / 2; l: colis.c; h: colis.c; p: colis.c; r: colis.c * 0.06; teinte: colis.papier }
    Pave { y: colis.c * 0.5; l: colis.c * 1.02; h: colis.c * 1.02; p: colis.c * 0.18; r: 0.5; teinte: colis.ruban; poli: 0.5 }
    Pave { y: colis.c * 0.5; l: colis.c * 0.18; h: colis.c * 1.02; p: colis.c * 1.02; r: 0.5; teinte: colis.ruban; poli: 0.5 }
    Repeater3D { model: [-1, 1]; Boule { required property int modelData; x: modelData * colis.c * 0.17; y: colis.c * 1.1; rx: colis.c * 0.18; ry: colis.c * 0.11; rz: colis.c * 0.09; eulerRotation.z: modelData * 24; teinte: colis.ruban; poli: 0.5 } }
}
