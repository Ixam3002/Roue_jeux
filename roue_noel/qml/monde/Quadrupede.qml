import QtQuick
import QtQuick3D

// Renne, ours polaire ou lapin, tourné vers +x. `allure` : trot, vol, repos ou bond.
Node {
    id: bete
    property string espece: "renne"
    property string allure: "trot"
    property color echarpe: "#C22A3A"
    property bool nezRouge: false
    property real t: 0
    property bool vivant: true
    readonly property bool renne: espece === "renne"
    readonly property bool ours: espece === "ours"
    readonly property color poil: renne ? "#9A6A45" : ours ? "#F3F1EA" : "#CDB49A"
    readonly property color clair: renne ? "#DDBB95" : ours ? "#FFFFFF" : "#F4ECE0"
    readonly property real cadence: allure === "vol" ? 6 : ours ? 4.2 : 8
    readonly property real amplitude: allure === "repos" ? 0 : allure === "vol" ? 30 : ours ? 20 : 26
    readonly property real saut: allure === "bond" ? Math.abs(Math.sin(t * 4)) : 0

    NumberAnimation on t { running: bete.vivant && bete.visible; from: 0; to: 628.318; duration: 628318; loops: Animation.Infinite }

    Node {          // renne et ours
        visible: bete.espece !== "lapin"
        y: bete.allure === "repos" ? 0 : Math.abs(Math.sin(bete.t * bete.cadence)) * (bete.ours ? 3 : 6)
        Repeater3D {
            model: [[-1, -1, 0], [-1, 1, 3.14], [1, -1, 3.14], [1, 1, 0]]
            Node {
                required property var modelData
                x: modelData[0] * (bete.ours ? 46 : 36); z: modelData[1] * (bete.ours ? 24 : 15); y: bete.ours ? 58 : 78
                eulerRotation.z: Math.sin(bete.t * bete.cadence + modelData[2]) * bete.amplitude
                Trait { points: bete.ours ? [0, 6, 0, 0, -24, 0, 2, -44, 0] : [0, 6, 0, 0, -36, 0, 0, -66, 0]; r: bete.ours ? 20 : 10; bout: bete.ours ? 17 : 6.5; teinte: bete.poil }
                Boule { visible: bete.ours; x: 8; y: -50; rx: 21; ry: 10; rz: 17; teinte: bete.poil }
                Pave { visible: bete.renne; y: -72; x: 1; l: 16; h: 13; p: 15; r: 5; teinte: "#4A3122" }
            }
        }
        Boule { visible: bete.renne; y: 92; rx: 56; ry: 29; rz: 26; teinte: bete.poil }
        Boule { visible: bete.renne; y: 84; rx: 44; ry: 25; rz: 23; teinte: bete.clair }
        Boule { visible: bete.ours; x: -8; y: 82; rx: 80; ry: 46; rz: 42; teinte: bete.poil }
        Boule { visible: bete.ours; x: 40; y: 88; rx: 40; ry: 38; rz: 36; teinte: bete.poil }
        Boule { x: bete.ours ? -88 : -56; y: bete.ours ? 92 : 104; r: bete.ours ? 10 : 9; teinte: bete.clair }
        Trait { visible: bete.renne; points: [38, 98, 0, 56, 122, 0, 64, 144, 0]; r: 17; bout: 14; teinte: bete.poil }
        // tête
        Node {
            x: bete.ours ? 92 : 72; y: bete.ours ? 112 : 156
            eulerRotation.z: Math.sin(bete.t * bete.cadence * 0.5) * 3
            Boule { rx: bete.ours ? 35 : 25; ry: bete.ours ? 31 : 22; rz: bete.ours ? 32 : 21; teinte: bete.poil }
            Boule { x: bete.ours ? 30 : 24; y: -8; rx: 20; ry: bete.ours ? 14 : 13; rz: 15; teinte: bete.clair }
            Boule { x: bete.ours ? 48 : 43; y: -2; r: bete.nezRouge ? 8.5 : 6; teinte: bete.nezRouge ? "#D2323E" : "#2B2A2E"; poli: 0.9 }
            Repeater3D {
                model: [-1, 1]
                Node {
                    required property int modelData
                    Boule { x: bete.ours ? 22 : 16; y: 8; z: modelData * (bete.ours ? 20 : 15); r: 3.8; teinte: "#231F20"; poli: 1 }
                    Boule { x: bete.ours ? -8 : -10; y: bete.ours ? 26 : 14; z: modelData * (bete.ours ? 20 : 26); rx: bete.ours ? 6 : 6; ry: bete.ours ? 10 : 6; rz: bete.ours ? 10 : 14; teinte: bete.poil }
                    Trait { visible: bete.renne; points: [-4, 18, modelData * 8, -10, 42, modelData * 20, -4, 66, modelData * 24]; r: 4.2; bout: 2.6; teinte: "#D8BE96" }
                    Trait { visible: bete.renne; points: [-10, 40, modelData * 19, 8, 52, modelData * 24]; r: 3.4; bout: 2.2; teinte: "#D8BE96" }
                }
            }
        }
        Tourne { x: bete.ours ? 66 : 57; y: bete.ours ? 100 : 124; eulerRotation.z: bete.ours ? -48 : -28; anneau: bete.ours ? [33, 9] : [16, 7]; teinte: bete.echarpe }
        Trait { points: bete.ours ? [64, 78, 34, 58, 58, 44, 52, 40, 40] : [52, 116, 16, 38, 104, 28, 24, 106, 32]; r: bete.ours ? 9 : 6.5; teinte: bete.echarpe }
    }
    Node {          // lapin
        visible: bete.espece === "lapin"
        y: bete.saut * 34
        eulerRotation.z: Math.cos(bete.t * 8) * 9 * (bete.allure === "bond" ? 1 : 0)
        Boule { y: 26; rx: 31; ry: 23; rz: 21; teinte: bete.poil }
        Boule { x: -31; y: 32; r: 9; teinte: "#FFFFFF" }
        Boule { x: 24; y: 50; r: 19; teinte: bete.poil }
        Boule { x: 38; y: 45; rx: 9; ry: 8; rz: 10; teinte: bete.clair }
        Boule { x: 46; y: 48; r: 2.8; teinte: "#C97A86" }
        Repeater3D {
            model: [-1, 1]
            Node {
                required property int modelData
                Boule { x: 33; y: 56; z: modelData * 12; r: 2.8; teinte: "#231F20"; poli: 1 }
                Trait { points: [16, 62, modelData * 7, 8, 84, modelData * 9, -2 - bete.saut * 12, 100, modelData * 11]; r: 6; bout: 4.5; teinte: bete.poil }
                Boule { x: -10; y: 6; z: modelData * 15; rx: 19; ry: 7; rz: 8; teinte: bete.poil }
                Boule { x: 20; y: 7; z: modelData * 10; rx: 9; ry: 7; rz: 6; teinte: bete.clair }
            }
        }
        Tourne { x: 16; y: 38; eulerRotation.z: -30; anneau: [15, 5]; teinte: bete.echarpe }
    }
}
