import QtQuick
import QtQuick3D

// Le traîneau lui-même, tourné vers +x : caisse, hotte et Père Noël.
Node {
    id: caisse
    property real t: 0
    property string posture: "coucou"
    property string expression: "joie"
    property real vent: 0
    property var pose: ({})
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
    Perso { x: 26; y: 26; scale: Qt.vector3d(0.86, 0.86, 0.86); eulerRotation.y: 62; espece: "pere_noel"; bonnet: "#C22A3A"; manteau: "#C22A3A"; foulard: false; vivant: false; t: caisse.t; posture: caisse.posture; expression: caisse.expression; vent: caisse.vent; pose: caisse.pose; jambes: false }
    Tourne { x: -40; y: 40; teinte: "#8A6242"; profil: [0, 0, 40, 6, 50, 40, 40, 78, 20, 96, 28, 108, 0, 108] }
    Colis { x: -52; y: 118; z: 12; c: 32; papier: "#2E7D55"; eulerRotation: Qt.vector3d(8, 20, 14) }
    Colis { x: -24; y: 116; z: -12; c: 28; papier: "#2F5FA8"; ruban: "#F4F0E8"; eulerRotation: Qt.vector3d(-6, 50, -12) }
}
