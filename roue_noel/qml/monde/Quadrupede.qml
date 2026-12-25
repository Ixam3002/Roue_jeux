import QtQuick
import QtQuick3D

// Renne, ours polaire ou lapin, tourné vers +x, aux pattes articulées.
// `allure` : trot, galop, vol, repos ou bond ; `pose` remplace des angles (numéros scénarisés).
Node {
    id: bete
    property string espece: "renne"
    property string allure: "trot"
    property color echarpe: "#C22A3A"
    property bool nezRouge: false
    property bool vivant: true
    property real t: 0
    property var pose: ({})
    property real raideur: 11
    property real yeux: 1
    property var a: viser()
    property real dernier: 0
    readonly property bool renne: espece === "renne"
    readonly property bool ours: espece === "ours"
    readonly property color poil: renne ? "#9A6A45" : ours ? "#F1EEE4" : "#CDB49A"
    readonly property color clair: renne ? "#DDBB95" : ours ? "#FFFFFF" : "#F4ECE0"
    readonly property real saut: allure === "bond" ? Math.max(0, Math.sin(t * 7)) : 0
    readonly property real cligne: t % 5.1 < 0.14 ? 0.1 : 1

    NumberAnimation on t { running: bete.vivant && bete.visible; from: 0; to: 628.318; duration: 628318; loops: Animation.Infinite }
    onTChanged: {
        const dt = Math.abs(t - dernier), k = dt > 0.25 ? 1 : 1 - Math.exp(-dt * raideur), c = viser(), n = {}
        dernier = t
        for (const cle in c) n[cle] = a[cle] + (c[cle] - a[cle]) * k
        a = n
    }
    // Pattes : ag, ad (avant), rg, rd (arrière) = angle de l'épaule ou de la hanche ; …g = pli du genou.
    function viser() {
        const p = { y: 0, tangage: 0, roulis: 0, lacet: 0, teteZ: 0, teteY: Math.sin(t * 0.6) * 8, teteX: 0, gueule: 0,
            ag: 0, ad: 0, rg: 0, rd: 0, agg: 0, adg: 0, rgg: 0, rdg: 0, queue: Math.sin(t * 5) * 10 }
        const pas = (w, dephasage, ampl, pli) => { const f = t * w + dephasage; return [Math.sin(f) * ampl, Math.max(0, Math.cos(f)) * pli] }
        let rythme = null
        if (allure === "trot") rythme = ours ? [3.1, [0, 3.14, 1.57, 4.71], 21, 38] : [8, [0, 3.14, 3.14, 0], 27, 52]
        else if (allure === "galop") rythme = [9.5, [0, 0.7, 3.3, 3.9], 40, 66]
        else if (allure === "vol") rythme = [7, [0, 0.8, 3.1, 3.8], 36, 60]
        if (rythme) {
            const m = rythme[1].map(d => pas(rythme[0], d, rythme[2], rythme[3]))
            Object.assign(p, { ag: m[0][0], agg: m[0][1], ad: m[1][0], adg: m[1][1], rg: m[2][0], rgg: m[2][1], rd: m[3][0], rdg: m[3][1] })
            const q = Math.sin(t * rythme[0])
            if (ours) Object.assign(p, { y: Math.abs(q) * 3, roulis: q * 4.5, lacet: q * 3, teteZ: -8 + Math.sin(t * rythme[0] * 2) * 4, teteY: -q * 9 })
            else Object.assign(p, { y: allure === "trot" ? Math.abs(q) * 6 : Math.max(0, q) * 16, tangage: allure === "trot" ? 0 : Math.cos(t * rythme[0]) * 7, teteZ: -Math.cos(t * rythme[0]) * 6 })
        }
        return Object.assign(p, pose)
    }

    Node {          // renne et ours
        visible: bete.espece !== "lapin"
        y: bete.a.y
        Node {
            id: corps
            readonly property real hx: bete.ours ? 46 : 36
            readonly property real hy: bete.ours ? 62 : 80
            x: -hx; y: hy                  // le corps pivote autour des hanches
            eulerRotation: Qt.vector3d(bete.a.roulis, bete.a.lacet, bete.a.tangage)
            Node {
                x: corps.hx; y: -corps.hy
                Repeater3D {
                    model: [["ag", 1, -1], ["ad", 1, 1], ["rg", -1, -1], ["rd", -1, 1]]
                    Node {
                        id: patte
                        required property var modelData
                        readonly property bool avant: modelData[1] > 0
                        readonly property real pli: bete.a[modelData[0] + "g"]
                        readonly property real l1: bete.ours ? 27 : 38
                        readonly property real l2: bete.ours ? 22 : 30
                        x: modelData[1] * corps.hx; y: corps.hy; z: modelData[2] * (bete.ours ? 25 : 14)
                        eulerRotation.z: bete.a[modelData[0]]
                        Boule { visible: bete.renne || !patte.avant; y: 2; rx: bete.ours ? 27 : 16; ry: bete.ours ? 30 : 21; rz: bete.ours ? 18 : 11; teinte: bete.poil }
                        Trait { points: [0, 4, 0, patte.avant ? 1 : -4, -patte.l1, 0]; r: bete.ours ? 20 : 10; bout: bete.ours ? 16.5 : 6.5; teinte: bete.poil }
                        Node {
                            x: patte.avant ? 1 : -4; y: -patte.l1; eulerRotation.z: patte.avant ? -patte.pli : -patte.pli * 0.9
                            Trait { points: [0, 0, 0, patte.avant ? 0 : 4, -patte.l2, 0]; r: bete.ours ? 16.5 : 6.5; bout: bete.ours ? 15.5 : 5; teinte: bete.poil }
                            Node {
                                x: patte.avant ? 0 : 4; y: -patte.l2
                                Boule { visible: bete.ours; x: 8; y: -4; rx: 22; ry: 10; rz: 17; teinte: bete.poil }
                                Repeater3D { model: bete.ours ? 3 : 0; Boule { required property int index; x: 27; y: -5; z: (index - 1) * 9; rx: 4; ry: 2.4; rz: 2.2; teinte: "#3A3530" } }
                                Pave { visible: bete.renne; y: -6; x: 2; l: 15; h: 13; p: 13; r: 5; teinte: "#4A3122" }
                            }
                        }
                    }
                }
                // tronc d'un seul tenant : croupe, ventre, épaules, encolure
                Trait { visible: bete.renne; points: [-44, 92, 0, -14, 90, 0, 26, 95, 0, 44, 102, 0]; r: 25; bout: 24; teinte: bete.poil }
                Boule { visible: bete.renne; x: -4; y: 82; rx: 40; ry: 22; rz: 21; teinte: bete.clair }
                Trait { visible: bete.renne; points: [38, 102, 0, 54, 124, 0, 62, 144, 0]; r: 19; bout: 13.5; teinte: bete.poil }
                Trait { visible: bete.ours; points: [-54, 80, 0, -20, 84, 0, 22, 90, 0, 58, 98, 0]; r: 41; bout: 33; teinte: bete.poil }
                Trait { visible: bete.ours; points: [44, 96, 0, 72, 106, 0, 88, 112, 0]; r: 34; bout: 25; teinte: bete.poil }
                Node { x: bete.ours ? -92 : -66; y: bete.ours ? 92 : 102; eulerRotation.y: bete.a.queue; Boule { x: -4; r: bete.ours ? 10 : 9; teinte: bete.clair } }
                // tête
                Node {
                    x: bete.ours ? 92 : 68; y: bete.ours ? 116 : 154
                    eulerRotation: Qt.vector3d(bete.a.teteX, bete.a.teteY, bete.a.teteZ)
                    Boule { x: 4; rx: bete.ours ? 32 : 24; ry: bete.ours ? 27 : 20; rz: bete.ours ? 28 : 19; teinte: bete.poil }
                    Trait { points: bete.ours ? [16, -3, 0, 40, -7, 0] : [14, -3, 0, 34, -9, 0]; r: bete.ours ? 18 : 14.5; bout: bete.ours ? 12.5 : 11; teinte: bete.clair }
                    Node { x: bete.ours ? 16 : 14; y: -12; eulerRotation.z: -bete.a.gueule * 30
                        Trait { points: [0, 0, 0, bete.ours ? 21 : 16, -1, 0]; r: bete.ours ? 9 : 7; bout: 6; teinte: bete.clair }
                        Boule { visible: bete.a.gueule > 0.15; x: 12; y: 5; rx: 12; ry: 3; rz: 6; teinte: "#C4636B" } }
                    Boule { visible: bete.a.gueule > 0.15; x: 22; y: -11; rx: 15; ry: 2 + bete.a.gueule * 6; rz: 8; teinte: "#5E1C24" }
                    Boule { x: bete.ours ? 53 : 45; y: bete.ours ? -2 : -4; rx: bete.nezRouge ? 8.5 : 6; ry: bete.nezRouge ? 8.5 : 5; rz: bete.nezRouge ? 8.5 : 7; teinte: bete.nezRouge ? "#D2323E" : "#2B2A2E"; poli: 0.9 }
                    Repeater3D {
                        model: [-1, 1]
                        Node {
                            required property int modelData
                            Boule { x: bete.ours ? 25 : 18; y: 8; z: modelData * (bete.ours ? 17 : 14); rx: 3.6; ry: Math.max(0.5, 4.2 * bete.yeux * bete.cligne); rz: 3.6; teinte: "#231F20"; poli: 1 }
                            Boule { x: bete.ours ? -10 : -10; y: bete.ours ? 22 : 12; z: modelData * (bete.ours ? 19 : 24); rx: 6; ry: bete.ours ? 9.5 : 6; rz: bete.ours ? 9.5 : 14; teinte: bete.poil }
                            Boule { visible: bete.ours; x: -5; y: 22; z: modelData * 19; rx: 3; ry: 6; rz: 6; teinte: "#D8C3BC" }
                            Trait { visible: bete.renne; points: [-4, 16, modelData * 8, -12, 38, modelData * 20, -6, 62, modelData * 25]; r: 4.2; bout: 2.4; teinte: "#D8BE96" }
                            Trait { visible: bete.renne; points: [-11, 36, modelData * 19, 8, 48, modelData * 24]; r: 3.4; bout: 2; teinte: "#D8BE96" }
                            Trait { visible: bete.renne; points: [-9, 50, modelData * 23, -24, 60, modelData * 24]; r: 3; bout: 2; teinte: "#D8BE96" }
                        }
                    }
                }
                Tourne { x: bete.ours ? 72 : 55; y: bete.ours ? 106 : 126; eulerRotation.z: bete.ours ? -62 : -26; anneau: bete.ours ? [31, 8] : [16.5, 6.5]; teinte: bete.echarpe }
                Node { x: bete.ours ? 74 : 50; y: bete.ours ? 80 : 117; z: bete.ours ? 26 : 16; eulerRotation: Qt.vector3d(Math.sin(bete.t * 6) * 9, 0, -bete.a.tangage + Math.sin(bete.t * 7) * 8)
                    Trait { points: bete.ours ? [0, 0, 0, -4, -20, 6, -6, -38, 5] : [0, 0, 0, -13, -9, 9, -28, -8, 12]; r: bete.ours ? 8.5 : 6; teinte: bete.echarpe } }
            }
        }
    }
    Node {          // lapin : s'étire en l'air, se tasse à la réception
        visible: bete.espece === "lapin"
        y: bete.saut * 40
        eulerRotation.z: bete.allure === "bond" ? Math.cos(bete.t * 7) * 20 * (bete.saut > 0 ? 1 : 0) : 0
        scale: Qt.vector3d(1 + bete.saut * 0.16, 1 - bete.saut * 0.08 - (bete.allure === "bond" && bete.saut === 0 ? 0.1 : 0), 1)
        Trait { points: [-16, 27, 0, 6, 28, 0, 20, 36, 0]; r: 22; bout: 16; teinte: bete.poil }
        Boule { x: -36; y: 32; r: 9; teinte: "#FFFFFF" }
        Node {
            x: 26; y: 50; eulerRotation: Qt.vector3d(bete.a.teteX, bete.a.teteY, bete.a.teteZ)
            Boule { rx: 19; ry: 17; rz: 17; teinte: bete.poil }
            Boule { x: 13; y: -5; rx: 9; ry: 8; rz: 11; teinte: bete.clair }
            Boule { x: 21; y: -1; r: 2.8; teinte: "#C97A86" }
            Repeater3D {
                model: [-1, 1]
                Node {
                    required property int modelData
                    Boule { x: 9; y: 6; z: modelData * 12.5; rx: 2.6; ry: Math.max(0.4, 3.2 * bete.cligne); rz: 2.6; teinte: "#231F20"; poli: 1 }
                    Node {      // l'oreille se couche dans l'élan
                        x: -8; y: 12; z: modelData * 7; eulerRotation: Qt.vector3d(modelData * 8, 0, 14 + bete.saut * 58 + bete.a.queue * 0.4)
                        Trait { points: [0, 0, 0, 0, 20, 0]; r: 5.6; bout: 6.4; teinte: bete.poil }
                        Node { y: 20; eulerRotation.z: bete.saut * 24 + bete.a.queue * 0.5; Trait { points: [0, 0, 0, 0, 20, 0]; r: 6.4; bout: 4; teinte: bete.poil } }
                    }
                }
            }
        }
        Repeater3D {
            model: [-1, 1]
            Node {
                required property int modelData
                Node { x: -14; y: 16; z: modelData * 14; eulerRotation.z: bete.saut * 74
                    Boule { rx: 15; ry: 13; rz: 9; teinte: bete.poil }
                    Trait { points: [-4, -8, 0, 14, -10, 0]; r: 6.5; teinte: bete.poil } }
                Node { x: 18; y: 24; z: modelData * 9; eulerRotation.z: -bete.saut * 62; Trait { points: [0, 0, 0, 4, -18, 0]; r: 6; bout: 5.5; teinte: bete.clair } }
            }
        }
        Tourne { x: 18; y: 39; eulerRotation.z: -34; anneau: [14.5, 4.6]; teinte: bete.echarpe }
    }
}
