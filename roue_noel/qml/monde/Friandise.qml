import QtQuick
import QtQuick3D

// Sucette (spirale) ou sucre d'orge, selon `canne`.
Node {
    id: bonbon
    property bool canne: false
    property color teinte: "#D96C7B"
    property real t: 0
    Node {
        visible: !bonbon.canne
        Trait { points: [0, 0, 0, 0, 150, 0]; r: 5; teinte: "#F7F3EA" }
        Node {
            y: 196
            Model { source: "#Cylinder"; eulerRotation.x: 90; scale: Qt.vector3d(1.16, 0.2, 1.16); materials: PrincipledMaterial { baseColor: "#FBF6EF"; roughness: 0.3 } }
            Tourne { eulerRotation.x: 90; anneau: [57, 10]; teinte: bonbon.teinte; poli: 0.6 }
            Trait { z: 10; r: 6.5; bout: 3; poli: 0.6; teinte: bonbon.teinte; points: { const l = []; for (let i = 0; i <= 22; i++) { const a = i * 0.72, d = 47 * (1 - i / 23); l.push(d * Math.cos(a), d * Math.sin(a), 0) } return l } }
        }
    }
    Node {
        visible: bonbon.canne
        Trait { points: [0, 0, 0, 0, 150, 0, 6, 186, 0, 34, 204, 0, 62, 186, 0, 66, 160, 0]; r: 15; teinte: "#FBF6EF"; poli: 0.4 }
        Repeater3D { model: 8
            Tourne { required property int index; readonly property bool droit: index < 5; readonly property real a: (index - 5) * 0.95 + 0.5
                x: droit ? 0 : 34 - 31 * Math.cos(a); y: droit ? 16 + index * 31 : 172 + 31 * Math.sin(a); eulerRotation.z: droit ? 24 : 24 - a * 57
                anneau: [11, 5.6]; teinte: "#C9303B"; poli: 0.4 } }
    }
}
