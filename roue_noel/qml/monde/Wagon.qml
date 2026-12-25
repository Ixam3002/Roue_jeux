import QtQuick
import QtQuick3D

// Élément du petit train, tourné vers +x : `genre` = loco, cadeaux ou lutin. `route` : distance parcourue.
Node {
    id: wagon
    property string genre: "loco"
    property color caisse: "#2F5FA8"
    property real route: 0
    property real t: 0
    component Roue3: Node {
        id: roue
        property real rr: 20
        property int cote: 1            // flanc du train : 1 ou -1
        eulerRotation.z: -wagon.route / (rr * 0.66) * 57.3
        Model { source: "#Cylinder"; eulerRotation.x: 90; scale: Qt.vector3d(roue.rr / 50, 0.1, roue.rr / 50); materials: PrincipledMaterial { baseColor: "#E2B04A"; roughness: 0.5 } }
        Repeater3D { model: 3; Pave { required property int index; z: 5 * roue.cote; eulerRotation.z: index * 60; l: roue.rr * 1.7; h: 4; p: 3; r: 1; teinte: "#8A3A2C" } }
    }
    component Essieu: Node {        // une roue de chaque côté
        id: essieu
        property real rayon: 20
        property real ecart: 42
        y: rayon + 1
        Trait { points: [0, 0, -essieu.ecart, 0, 0, essieu.ecart]; r: 4; teinte: "#2B2A2E" }
        Roue3 { z: essieu.ecart; rr: essieu.rayon }
        Roue3 { z: -essieu.ecart; rr: essieu.rayon; cote: -1 }
    }
    Node {      // locomotive
        visible: wagon.genre === "loco"
        Pave { y: 44; l: 170; h: 18; p: 74; r: 6; teinte: "#7A2430" }
        Model { source: "#Cylinder"; x: 28; y: 86; eulerRotation.z: 90; scale: Qt.vector3d(0.7, 1.1, 0.7); materials: PrincipledMaterial { baseColor: "#2E7D55"; roughness: 0.6 } }
        Boule { x: 84; y: 86; rx: 8; ry: 28; rz: 28; teinte: "#E2B04A"; poli: 0.7 }
        Boule { x: 94; y: 104; r: 10; teinte: "#FFE7A8"; poli: 0.9 }
        Repeater3D { model: [-14, 26, 64]; Model { required property real modelData; source: "#Cylinder"; x: modelData; y: 86; eulerRotation.z: 90; scale: Qt.vector3d(0.72, 0.06, 0.72); materials: PrincipledMaterial { baseColor: "#E2B04A"; roughness: 0.35 } } }
        Tourne { x: 58; y: 112; profil: [12, 0, 12, 30, 20, 44, 20, 50, 0, 50]; lisse: false; teinte: "#2B2A2E" }
        Pave { x: -54; y: 90; l: 62; h: 76; p: 78; r: 8; teinte: "#C22A3A" }
        Repeater3D { model: [[-80, -34], [-80, 34], [-28, -34], [-28, 34]]; Pave { required property var modelData; x: modelData[0]; z: modelData[1]; y: 150; l: 7; h: 56; p: 7; r: 2; teinte: "#C22A3A" } }
        Pave { x: -54; y: 182; l: 80; h: 14; p: 92; r: 7; teinte: "#F7F9FC" }
        Perso { visible: wagon.genre === "loco"; x: -58; y: 62; scale: Qt.vector3d(0.52, 0.52, 0.52); vivant: false; t: wagon.t; eulerRotation.y: 62; jambes: false; bonnet: "#2F5FA8"; manteau: "#2F5FA8"; posture: Math.sin(wagon.t * 0.8) > 0.2 ? "coucou" : "bras_baisses" }
        Repeater3D { model: [[-54, 28], [18, 21], [62, 21]]; Essieu { required property var modelData; x: modelData[0]; rayon: modelData[1]; ecart: 42 } }
    }
    Node {      // wagons
        visible: wagon.genre !== "loco"
        eulerRotation.x: Math.sin(wagon.t * 7) * 1.6
        Pave { y: 62; l: 128; h: 48; p: 80; r: 8; teinte: wagon.caisse }
        Pave { y: 88; l: 136; h: 9; p: 88; r: 4; teinte: "#F4F0E8" }
        Pave { x: 78; y: 40; l: 40; h: 7; p: 10; r: 3; teinte: "#2B2A2E" }
        Repeater3D { model: [-40, 40]; Essieu { required property real modelData; x: modelData; rayon: 20; ecart: 44 } }
        Colis { visible: wagon.genre === "cadeaux"; x: -28; y: 84 + Math.abs(Math.sin(wagon.t * 7)) * 3; c: 48; papier: "#C22A3A" }
        Colis { visible: wagon.genre === "cadeaux"; x: 28; y: 84 + Math.abs(Math.sin(wagon.t * 7 + 1)) * 4; z: 6; c: 40; papier: "#2E7D55"; eulerRotation.y: 24 }
        Perso { visible: wagon.genre === "lutin"; y: 44; scale: Qt.vector3d(0.7, 0.7, 0.7); vivant: false; t: wagon.t; eulerRotation.y: 50; posture: Math.sin(wagon.t * 0.9) > -0.2 ? "bras_leves" : "rire"; expression: "joie"; vent: 0.35 }
    }
}
