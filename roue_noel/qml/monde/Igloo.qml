import QtQuick
import QtQuick3D

// Igloo ; un pingouin en sort quand `porte` augmente.
Node {
    id: igloo
    property real porte: 0
    property real occupant: 0
    property real cheminee: 0
    readonly property vector3d fumee: Qt.vector3d(x, y + 176 * scale.y, z)
    Tourne { teinte: "#EAF3FA"; profil: { const l = []; for (let i = 0; i <= 12; i++) { const a = i / 12 * Math.PI / 2; l.push(128 * Math.cos(a), 160 * Math.sin(a)) } return l } }
    Repeater3D { model: [36, 74, 112].map(y => [128 * Math.sqrt(1 - y * y / 25600), y]); Tourne { required property var modelData; y: modelData[1]; anneau: [modelData[0], 1.6]; teinte: "#A9C6DC" } }
    Repeater3D {    // joints verticaux
        model: 27
        Trait {
            required property int index
            readonly property int e: index % 3
            readonly property real a: (Math.floor(index / 3) - 4 + e * 0.5) * 0.36
            function point(y) { const d = 128 * Math.sqrt(1 - y * y / 25600); return [Math.sin(a) * d, y, Math.cos(a) * d] }
            points: [...point([2, 38, 76][e]), ...point([19, 56, 94][e]), ...point([34, 72, 110][e])]
            r: 1.5; teinte: "#A9C6DC"
        }
    }
    Node {
        z: 112
        Tourne { eulerRotation.x: 90; teinte: "#F6FAFD"; profil: [54, 0, 54, 48, 40, 48, 40, 0]; lisse: false; y: 16 }
        Tourne { eulerRotation.x: 90; y: 16; z: 47; anneau: [47, 9]; teinte: "#FFFFFF" }
        Boule { y: 16; z: 6; rx: 41; ry: 41; rz: 3; teinte: "#6B4A24" }
        Boule { y: 12; z: 10; rx: 36; ry: 34; rz: 3; teinte: "#FFCF7A" }
        Loader3D { active: igloo.porte > 0; z: -34 + igloo.porte * 120; sourceComponent: Perso { scale: Qt.vector3d(0.46, 0.46, 0.46); espece: "pingouin"; habille: false; bonnet: "#C22A3A"; echarpe: "#C22A3A"; posture: "coucou" } }
    }
    Trait { x: 40; y: 120; z: 10; points: [0, 0, 0, 0, 52, 0]; r: 11; teinte: "#8C97A8" }
}
