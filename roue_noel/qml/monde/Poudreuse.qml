import QtQuick
import QtQuick3D

// Neige soulevée derrière les skis et la luge (part vers -z).
Node {
    id: neige
    property real t: 0
    NumberAnimation on t { from: 0; to: 1; duration: 700; loops: Animation.Infinite; running: neige.visible }
    Repeater3D { model: 9
        Boule { required property int index; readonly property real a: (neige.t + index / 9) % 1
            z: -a * 90; x: Math.sin(index * 2.4) * 26; y: Math.sin(a * Math.PI) * (16 + index * 3 % 22); r: 11 * (1 - a) + 1; teinte: "#FFFFFF" } }
}
