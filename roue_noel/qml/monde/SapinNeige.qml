import QtQuick
import QtQuick3D

// Sapin enneigé (260 de haut) ; `boules` pour la version décorée.
Node {
    id: sapin
    property color vert: "#2F6B4B"
    property bool boules: false
    property int graine: 0
    Tourne { teinte: "#6B4A34"; profil: [14, 0, 11, 40]; lisse: false }
    Repeater3D {
        model: [[34, 84, 104], [92, 66, 92], [146, 46, 82]]
        Node {
            required property var modelData
            y: modelData[0]
            Tourne { teinte: sapin.vert; profil: [0, 6, modelData[1] * 0.7, 2, modelData[1], 0, modelData[1] * 0.93, 12, modelData[1] * 0.5, modelData[2] * 0.52, modelData[1] * 0.16, modelData[2] * 0.9, 0, modelData[2]] }
            Tourne { castsShadows: false; teinte: "#F6F9FD"; y: 5; profil: [modelData[1] * 0.74, modelData[2] * 0.2, modelData[1] * 0.68, modelData[2] * 0.32, modelData[1] * 0.45, modelData[2] * 0.6, modelData[1] * 0.17, modelData[2] * 0.93, 0, modelData[2] * 1.03] }
        }
    }
    Repeater3D {
        model: sapin.boules ? 15 : 0
        Boule {
            required property int index
            readonly property real a: index * 2.4
            readonly property real h: [44, 100, 154][index % 3]
            readonly property real d: [78, 61, 42][index % 3]
            x: Math.cos(a) * d; z: Math.sin(a) * d; y: h
            castsShadows: false; r: 8; poli: 0.8; teinte: ["#C22A3A", "#E2B04A", "#F4F0E8", "#2F5FA8"][index % 4]
        }
    }
    Boule { visible: sapin.boules; y: 232; r: 11; teinte: "#FFD978"; poli: 0.6 }
}
