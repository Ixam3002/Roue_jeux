import QtQuick
import QtQuick3D

// Fumée de cheminée : des volutes qui montent, grossissent et s'effacent.
Node {
    id: volutes
    property int graine: 0
    property real t: 0                  // temps en secondes / 6, donné par le décor
    Repeater3D {
        model: 8
        Boule {
            required property int index
            readonly property real a: (volutes.t + index / 8 + volutes.graine * 0.31) % 1
            x: -a * a * 95 + Math.sin(a * 7 + index) * 9; y: a * 215; z: Math.cos(index * 2) * 6
            r: 8 + a * 25; ry: r * 0.86; teinte: "#EEF2F8"; castsShadows: false; receivesShadows: false
            opacity: Math.min(1, a * 6) * 0.85 * (1 - a * a)
        }
    }
}
