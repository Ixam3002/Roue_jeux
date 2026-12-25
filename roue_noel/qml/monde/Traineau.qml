import QtQuick
import QtQuick3D

// Attelage volant : quatre rennes, le Père Noël, sa hotte, et un lutin accroché derrière.
Node {
    id: attelage
    property real t: 0
    NumberAnimation on t { running: attelage.visible; from: 0; to: 628.318; duration: 628318; loops: Animation.Infinite }

    Node {
        eulerRotation.z: Math.sin(attelage.t * 1.6) * 3
        // caisse
        Pave { y: 44; l: 170; h: 46; p: 84; r: 18; teinte: "#B3273A" }
        Pave { x: -78; y: 78; l: 22; h: 96; p: 84; r: 10; teinte: "#B3273A"; eulerRotation.z: 10 }
        Trait { points: [78, 50, 0, 104, 74, 0, 108, 102, 0, 92, 112, 0]; r: 20; bout: 9; teinte: "#B3273A" }
        Repeater3D { model: [-1, 1]
            Node { required property int modelData; z: modelData * 44
                Trait { points: [-88, 126, 0, -70, 66, 0, 40, 62, 0, 84, 72, 0, 100, 104, 0]; r: 4; teinte: "#E2B04A"; poli: 0.8 }
                Trait { points: [-104, 2, 0, 70, 0, 0, 122, 12, 0, 136, 42, 0]; r: 5; teinte: "#E2B04A"; poli: 0.8 }
                Trait { points: [-52, 4, 0, -46, 26, 0]; r: 4; teinte: "#E2B04A"; poli: 0.8 }
                Trait { points: [48, 4, 0, 42, 26, 0]; r: 4; teinte: "#E2B04A"; poli: 0.8 } } }
        Perso { x: 26; y: 26; scale: Qt.vector3d(0.86, 0.86, 0.86); eulerRotation.y: 62; espece: "pere_noel"; bonnet: "#C22A3A"; manteau: "#C22A3A"; foulard: false; posture: "coucou" }
        Tourne { x: -40; y: 40; teinte: "#8A6242"; profil: [0, 0, 40, 6, 50, 40, 40, 78, 20, 96, 28, 108, 0, 108] }
        Colis { x: -52; y: 118; z: 12; c: 32; papier: "#2E7D55"; eulerRotation: Qt.vector3d(8, 20, 14) }
        Colis { x: -24; y: 116; z: -12; c: 28; papier: "#2F5FA8"; ruban: "#F4F0E8"; eulerRotation: Qt.vector3d(-6, 50, -12) }
    }
    // lutin accroché à la corde
    Trait { points: [-84, 60, 0, -130, 52 + Math.sin(attelage.t * 3) * 5, 0, -176, 56 + Math.sin(attelage.t * 3) * 9, 0]; r: 2.6; teinte: "#D9C08C" }
    Perso { x: -318; y: 40 + Math.sin(attelage.t * 3) * 9; scale: Qt.vector3d(0.72, 0.72, 0.72); eulerRotation: Qt.vector3d(0, 0, -78 + Math.sin(attelage.t * 3 + 0.6) * 7); espece: "lutin"; posture: "bras_leves" }
    // rennes, deux par deux, et rênes
    Repeater3D {
        model: [[230, -34, 0], [230, 34, 1.4], [400, -34, 0.8], [400, 34, 2.2]]
        Node {
            required property var modelData
            required property int index
            x: modelData[0]; z: modelData[1]; y: 6 + Math.sin(attelage.t * 2.4 + modelData[2]) * 9
            Quadrupede { allure: "vol"; nezRouge: index === 3; echarpe: index % 2 ? "#2E7D55" : "#C22A3A"; t: attelage.t + modelData[2]; vivant: false }
        }
    }
    Trait { points: [60, 112, 30, 170, 104, 40, 280, 108, 46, 450, 112, 46]; r: 2; teinte: "#6E4630" }
    Trait { points: [60, 112, -20, 170, 104, -30, 280, 108, -24, 450, 112, -24]; r: 2; teinte: "#6E4630" }
}
