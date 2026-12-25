import QtQuick
import QtQuick3D

// Petit train de bois qui livre les cadeaux.
Node {
    id: train
    property real t: 0
    NumberAnimation on t { running: train.visible; from: 0; to: 628.318; duration: 628318; loops: Animation.Infinite }
    component Roue3: Node {
        property real rr: 20
        Model { source: "#Cylinder"; eulerRotation.x: 90; scale: Qt.vector3d(parent.rr / 50, 0.1, parent.rr / 50); materials: PrincipledMaterial { baseColor: "#E2B04A"; roughness: 0.5 } }
        Node { eulerRotation.z: -train.t * 160; Repeater3D { model: 3; Pave { required property int index; z: 5; eulerRotation.z: index * 60; l: parent.rr * 1.7; h: 4; p: 3; r: 1; teinte: "#8A3A2C" } } }
    }
    Node {      // locomotive
        x: 210
        Pave { y: 44; l: 170; h: 18; p: 74; r: 6; teinte: "#7A2430" }
        Model { source: "#Cylinder"; x: 28; y: 86; eulerRotation.z: 90; scale: Qt.vector3d(0.7, 1.1, 0.7); materials: PrincipledMaterial { baseColor: "#2E7D55"; roughness: 0.6 } }
        Boule { x: 84; y: 86; rx: 8; ry: 28; rz: 28; teinte: "#E2B04A"; poli: 0.7 }
        Repeater3D { model: [-14, 26, 64]; Model { required property real modelData; source: "#Cylinder"; x: modelData; y: 86; eulerRotation.z: 90; scale: Qt.vector3d(0.72, 0.06, 0.72); materials: PrincipledMaterial { baseColor: "#E2B04A"; roughness: 0.35 } } }
        Tourne { x: 58; y: 112; profil: [12, 0, 12, 30, 20, 44, 20, 50, 0, 50]; lisse: false; teinte: "#2B2A2E" }
        Pave { x: -54; y: 96; l: 62; h: 88; p: 78; r: 8; teinte: "#C22A3A" }
        Pave { x: -54; y: 146; l: 80; h: 14; p: 92; r: 7; teinte: "#F7F9FC" }
        Pave { x: -54; y: 110; l: 34; h: 32; p: 80; r: 6; teinte: "#FFDf9A"; lueur: "#80602A" }
        Repeater3D { model: 4; Boule { required property int index; readonly property real a: (train.t * 0.6 + index / 4) % 1; x: 58 - a * 120; y: 176 + a * 110; r: 9 + a * 26; teinte: "#F2F4F8"; opacity: 0.75 * (1 - a) } }
        Roue3 { x: -54; y: 28; z: 42; rr: 28 }
        Roue3 { x: 18; y: 22; z: 42; rr: 21 }
        Roue3 { x: 62; y: 22; z: 42; rr: 21 }
    }
    Repeater3D {    // wagons
        model: ["#2F5FA8", "#D9A441"]
        Node {
            id: wagon
            required property string modelData
            required property int index
            x: 40 - index * 160; y: Math.abs(Math.sin(train.t * 5 + index)) * 2
            Pave { y: 62; l: 128; h: 48; p: 80; r: 8; teinte: wagon.modelData }
            Pave { y: 88; l: 136; h: 9; p: 88; r: 4; teinte: "#F4F0E8" }
            Pave { x: 74; y: 40; l: 30; h: 7; p: 10; r: 3; teinte: "#2B2A2E" }
            Roue3 { x: -40; y: 21; z: 44 }
            Roue3 { x: 40; y: 21; z: 44 }
            Colis { visible: wagon.index === 0; x: -28; y: 84; c: 48; papier: "#C22A3A" }
            Colis { visible: wagon.index === 0; x: 28; y: 84; z: 6; c: 40; papier: "#2E7D55"; eulerRotation.y: 24 }
            Perso { visible: wagon.index === 1; y: 40; scale: Qt.vector3d(0.7, 0.7, 0.7); eulerRotation.y: 40; posture: "coucou" }
        }
    }
}
