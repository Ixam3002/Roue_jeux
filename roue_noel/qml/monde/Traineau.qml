import QtQuick
import QtQuick3D

// Attelage volant : quatre rennes, le Père Noël, sa hotte, et un lutin accroché derrière.
Node {
    id: attelage
    property real t: 0
    NumberAnimation on t { running: attelage.visible; from: 0; to: 628.318; duration: 628318; loops: Animation.Infinite }

    Caisse { t: attelage.t; eulerRotation.z: Math.sin(attelage.t * 1.6) * 3 }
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
