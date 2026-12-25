import QtQuick
import QtQuick3D

// Figurine debout (environ 210 de haut), tournée vers la caméra. Toutes les espèces partagent le corps.
Node {
    id: perso

    property string espece: "lutin"         // pere_noel, lutin, renne, bonhomme_neige, pingouin, pain_epice, casse_noisette
    property color bonnet: "#C22A3A"
    property color echarpe: "#E9E2D3"
    property color manteau: "#2E7D55"
    property bool habille: true             // sans manteau : corps nu (pingouin, bonhomme de neige)
    property string posture: "bras_baisses" // coucou, bras_leves, penche, saute, marche, assis, porte, rire, tire, lance, furtif, surprise
    property bool jambes: true
    property bool salopette: espece === "lutin"      // sinon : manteau
    property color chemise: "#F0E4CC"
    readonly property real fin: salopette ? 0.7 : 1     // les lutins en salopette sont tout minces
    property bool foulard: true
    property bool vivant: true
    property real t: 0                      // temps, en secondes

    readonly property bool neige: espece === "bonhomme_neige"
    readonly property color peau: ({ pere_noel: "#F0C09A", lutin: "#F3C9A6", renne: "#9A6A45", bonhomme_neige: "#F7F9FC", pingouin: "#2C3A55", pain_epice: "#B4723F", casse_noisette: "#EFC39E" }[espece])
    readonly property color jambe: ({ pere_noel: "#A92433", lutin: "#C9503F", renne: "#7F5536", bonhomme_neige: "#F7F9FC", pingouin: "#2C3A55", pain_epice: "#B4723F", casse_noisette: "#F2EFE8" }[espece])
    readonly property color pied: ({ pere_noel: "#2B2A2E", lutin: "#7A4A2F", renne: "#4A3122", bonhomme_neige: "#F7F9FC", pingouin: "#EE9A3A", pain_epice: "#B4723F", casse_noisette: "#2B2A2E" }[espece])
    // Pose : angles des articulations, en degrés. `pose` remplace ce que dit la posture (numéros scénarisés).
    // Bras et jambes : [avant(-)/arrière(+), écartement, coude ou genou] ; g : gauche, d : droite.
    property var pose: ({})
    property real raideur: 13               // vitesse à laquelle le corps rejoint sa pose
    property string expression: posture === "surprise" ? "peur" : posture === "rire" || posture === "coucou" || posture === "saute" ? "joie" : posture === "tire" || posture === "porte" ? "effort" : "neutre"
    property real vent: 0                   // 0 à 1 : bonnet et écharpe plaqués en arrière
    property real yeuxOuverts: 1
    property real chevilles: 1              // 1 : pieds à plat, 0 : pieds dans l'axe des jambes
    property Component enMain: null         // objet tenu (propriété `cote`)
    property Component auPied: null         // ski, patin…
    property var a: viser()                 // pose courante, adoucie
    property real dernier: 0

    NumberAnimation on t { running: perso.vivant && perso.visible; from: 0; to: 628.318; duration: 628318; loops: Animation.Infinite }
    onTChanged: {
        const dt = Math.abs(t - dernier), k = dt > 0.25 ? 1 : 1 - Math.exp(-dt * raideur), c = viser(), n = {}
        dernier = t
        for (const cle in c) n[cle] = a[cle] + (c[cle] - a[cle]) * k
        a = n
    }

    function viser() {
        const r = Math.sin(t * 2.2), s = (f, d = 0) => Math.sin(t * f + d)
        const p = { y: 0, busteX: r * 0.8, busteY: 0, busteZ: 0, teteX: 0, teteY: s(0.7) * 5, teteZ: r * 1.5,
            gx: 4, gz: 9 + r * 1.5, gc: -14, gcz: 0, dx: 4, dz: 9 + r * 1.5, dc: -14, dcz: 0,
            jgx: 0, jgz: 0, jgg: 0, jdx: 0, jdz: 0, jdg: 0, pointe: s(1.7) * 5, bouche: 0 }
        switch (posture) {
        case "coucou": Object.assign(p, { dz: 128, dx: -8, dcz: 34 + s(7) * 26, dc: 0, busteZ: -3, teteZ: 7 + r * 2, pointe: s(7) * 7 }); break
        case "bras_leves": Object.assign(p, { gz: 142 + s(5) * 6, dz: 142 + s(5, 1) * 6, gcz: 18, dcz: 18, gc: 0, dc: 0, teteX: -8 }); break
        case "penche": Object.assign(p, { busteZ: -13, teteZ: 9, jdx: -4 }); p.racineZ = 0; break
        case "saute": { const h = Math.abs(s(3.6)); Object.assign(p, { y: 6 + h * 30, gz: 100 + h * 34, dz: 100 + h * 34, jgx: -30 * h, jdx: -14 * h, jgg: 55 * h, jdg: 40 * h, pointe: -h * 26 }); break }
        case "surprise": Object.assign(p, { busteX: -9, gz: 122 + s(30) * 7, dz: 122 + s(28) * 7, gcz: 30, dcz: 30, teteX: -9, bouche: 1, pointe: -24 }); break
        case "rire": { const h = Math.abs(s(8)); Object.assign(p, { y: -h * 4, busteX: 9 - h * 14, gx: -46, dx: -46, gz: -4, dz: -4, gc: -58, dc: -58, teteX: -8 - h * 9, bouche: 0.55 + h * 0.4, jgg: 9 * h, jdg: 9 * h, jgx: -5 * h, jdx: -5 * h, pointe: s(16) * 12 }); break }
        case "tire": Object.assign(p, { y: -9, busteX: -24 + s(9) * 4, gx: -84, dx: -84, gz: -3, dz: -3, gc: -6, dc: -6, teteX: 14, jgx: -38, jgg: 40, jdx: -8, jdg: 44, bouche: 0.3 }); break
        case "porte": Object.assign(p, { busteX: -6, gx: -48, dx: -48, gz: 6, dz: 6, gc: -44, dc: -44 }); break
        case "lance": Object.assign(p, { busteY: -24, busteX: -8, dz: 138, dx: 18, dcz: 40, gx: -50, gz: 20, jgx: -20, jdx: 14, teteX: -4 }); break
        case "assis": Object.assign(p, { y: -34, busteX: 4, jgx: -84 + s(3) * 5, jdx: -84 + s(3, 1.4) * 5, jgg: 22 + s(3) * 14, jdg: 22 + s(3, 1.4) * 14, gx: -20, dx: -20, gz: 16, dz: 16 }); break
        case "furtif": { const q = s(5); Object.assign(p, { y: -8 + Math.abs(q) * 4, busteX: 20, gx: -52 + q * 14, dx: -52 - q * 14, gc: -64, dc: -64, jgx: -22 + q * 26, jdx: -22 - q * 26, jgg: 34 + Math.max(0, -q) * 30, jdg: 34 + Math.max(0, q) * 30, teteX: -14, teteY: s(2.2) * 38 }); break }
        case "marche": {            // cycle de marche : le genou se plie quand la jambe revient vers l'avant
            const w = espece === "pingouin" ? 9 : 7.4, q = s(w), q2 = Math.cos(t * w)
            if (espece === "pingouin") Object.assign(p, { y: Math.abs(q) * 4, busteZ: q * 11, teteZ: -q * 7, jgx: q * 17, jdx: -q * 17, jgg: Math.max(0, q2) * 22, jdg: Math.max(0, -q2) * 22, gz: 26 + q * 9, dz: 26 - q * 9, gx: 16, dx: 16, busteY: q * 7, pointe: -q * 13 })
            else Object.assign(p, { y: Math.abs(q2) * 5 - 3, busteX: 7, busteY: q * 8, busteZ: q * 2.5, teteY: -q * 6, teteZ: -q * 2, jgx: q * 30 - 6, jdx: -q * 30 - 6, jgg: 8 + Math.max(0, -q2) * 48, jdg: 8 + Math.max(0, q2) * 48, gx: -q * 32, dx: q * 32, gc: -34 + q * 14, dc: -34 - q * 14, pointe: q * 9 })
            break }
        }
        return Object.assign(p, pose)
    }
    readonly property var visage: ({        // [ouverture des yeux, bouche, sourcils (° vers l'intérieur), hauteur des sourcils]
        neutre: [1, 0, 0, 0], joie: [0.82, 0.45, -8, 2], peur: [1.42, 1, -22, 7], effort: [0.62, 0.18, 24, -3],
        fier: [0.5, 0.2, 8, 3], sonne: [0.5, 0.3, -16, 2], dort: [0.08, 0.1, 0, 0] })[expression]
    readonly property real cligne: t % 4.3 < 0.13 ? 0.12 : 1

    Node {
        id: corps
        y: perso.a.y
        eulerRotation.z: perso.posture === "penche" ? 13 : 0

        Repeater3D {        // jambes : cuisse, genou, tibia, cheville
            model: perso.neige || !perso.jambes ? 0 : [-1, 1]
            Node {
                id: hanche
                required property int modelData
                readonly property real rx: modelData < 0 ? perso.a.jgx : perso.a.jdx
                readonly property real pli: modelData < 0 ? perso.a.jgg : perso.a.jdg
                readonly property real gros: perso.salopette ? 10.5 : 13
                readonly property color tissu: perso.salopette ? perso.manteau : perso.jambe
                x: modelData * 17 * perso.fin; y: 52
                eulerRotation: Qt.vector3d(rx, 0, modelData * (modelData < 0 ? perso.a.jgz : perso.a.jdz))
                Trait { points: [0, 2, 0, 0, -19, 0]; r: hanche.gros + 1; bout: hanche.gros; teinte: hanche.tissu }
                Node {
                    y: -19; eulerRotation.x: hanche.pli
                    Trait { points: [0, 0, 0, 0, -16, 0]; r: hanche.gros; bout: hanche.gros - 1.4; teinte: hanche.tissu }
                    Tourne { visible: perso.salopette; y: -14; anneau: [8.5, 3]; teinte: Qt.lighter(perso.manteau, 1.35) }
                    Node {
                        y: -25; eulerRotation.x: -(hanche.rx + hanche.pli) * perso.chevilles
                        Pave { z: 7; l: perso.espece === "pingouin" ? 34 : perso.salopette ? 20 : 27; h: perso.salopette ? 14 : 17; p: perso.salopette ? 34 : 42; r: 8.5; teinte: perso.pied }
                        Loader3D { active: perso.auPied !== null; sourceComponent: perso.auPied }
                    }
                }
            }
        }
        Node {          // tout ce qui est au-dessus des hanches pivote autour d'elles
        id: buste
        y: 50; pivot: Qt.vector3d(0, 50, 0)
        eulerRotation: Qt.vector3d(perso.a.busteX, perso.a.busteY, perso.a.busteZ)

        // tronc
        Tourne { visible: perso.habille && !perso.salopette; teinte: perso.manteau; profil: [0, 36, 40, 37, 48, 44, 45, 66, 37, 92, 26, 112, 0, 118] }
        Tourne { visible: perso.habille && !perso.salopette; teinte: "#F4F0E8"; y: 42; anneau: [44, 7] }
        Node {              // salopette : chemise rayée, pantalon, bavette, bretelles, poche
            visible: perso.salopette
            scale: Qt.vector3d(perso.fin, 1, perso.fin)
            Tourne { teinte: perso.chemise; profil: [0, 40, 33, 44, 37, 64, 34, 88, 26, 110, 0, 118] }
            Repeater3D { model: [[37.2, 82], [33.6, 94], [28.6, 106]]; Tourne { required property var modelData; y: modelData[1]; anneau: [modelData[0] - 2.2, 2]; teinte: "#C9503F" } }
            Tourne { teinte: perso.manteau; profil: [0, 28, 30, 30, 39, 42, 41, 60, 39.5, 76, 36, 78, 0, 78] }
            Pave { y: 88; z: 34; eulerRotation.x: -12; l: 42; h: 34; p: 7; r: 3.4; teinte: perso.manteau }
            Pave { y: 88; z: 38.4; eulerRotation.x: -12; l: 22; h: 16; p: 3; r: 1.5; teinte: Qt.lighter(perso.manteau, 1.3) }
            Repeater3D { model: [-1, 1]
                Node { required property int modelData
                    Trait { points: [modelData * 16, 100, 34, modelData * 19, 113, 20, modelData * 18, 116, 0, modelData * 13, 100, -28, modelData * 8, 78, -38]; r: 4.2; teinte: perso.manteau }
                    Boule { x: modelData * 15.5; y: 101; z: 38; rx: 4; ry: 4; rz: 2.4; teinte: "#E2B04A"; poli: 0.8 } } }
        }
        Boule { visible: perso.neige; y: perso.habille ? 34 : 46; r: perso.habille ? 38 : 52; teinte: perso.peau }
        Tourne { visible: !perso.habille && !perso.neige; teinte: perso.peau; profil: [0, 26, 34, 28, 47, 44, 46, 68, 38, 94, 27, 114, 0, 120] }
        Boule { visible: !perso.habille && perso.espece === "pingouin"; y: 70; z: 13; rx: 35; ry: 42; rz: 36; teinte: "#F5F3EC" }
        Tourne { visible: perso.habille && perso.espece === "pere_noel"; teinte: "#2B2A2E"; y: 74; anneau: [40, 6] }
        Pave { visible: perso.habille && perso.espece === "pere_noel"; y: 74; z: 45; l: 20; h: 17; p: 6; r: 2.5; teinte: "#E2B04A"; poli: 0.8 }
        Repeater3D {        // boutons
            model: perso.espece === "pere_noel" || perso.salopette || !perso.habille && !perso.neige ? 0 : [58, 78, 97]
            Boule { required property real modelData; y: modelData; z: perso.neige && !perso.habille ? 50 - Math.abs(modelData - 60) * 0.32 : 47 - (modelData - 58) * 0.42; r: 3.6; teinte: perso.neige ? "#2B2A2E" : "#E2B04A"; poli: 0.7 }
        }
        Repeater3D {        // bras : épaule, coude, main
            model: [-1, 1]
            Node {
                id: epaule
                required property int modelData
                readonly property bool g: modelData < 0
                readonly property real gros: perso.salopette ? 8 : perso.espece === "pingouin" ? 10 : 11.5
                readonly property color tissu: perso.salopette ? perso.chemise : perso.habille ? perso.manteau : perso.peau
                x: modelData * (perso.salopette ? 23 : 30); y: perso.salopette ? 106 : 103
                eulerRotation: Qt.vector3d(g ? perso.a.gx : perso.a.dx, 0, modelData * (g ? perso.a.gz : perso.a.dz))
                Trait { points: [0, 0, 0, epaule.modelData * 5, -23, 1]; r: epaule.gros; bout: epaule.gros - 0.6; teinte: epaule.tissu }
                Node {
                    x: epaule.modelData * 5; y: -23; z: 1
                    eulerRotation: Qt.vector3d(epaule.g ? perso.a.gc : perso.a.dc, 0, epaule.modelData * (epaule.g ? perso.a.gcz : perso.a.dcz))
                    Trait { points: [0, 0, 0, epaule.modelData * 1.5, -20, 1.5]; r: epaule.gros - 0.6; bout: perso.espece === "pingouin" ? 7 : epaule.gros - 1.4; teinte: epaule.tissu }
                    Tourne { visible: perso.habille; x: epaule.modelData * 1.5; y: -20; z: 1.5; anneau: perso.salopette ? [6.5, 3] : [9, 4]; teinte: perso.salopette ? "#C9503F" : "#F4F0E8" }
                    Node {
                        x: epaule.modelData * 2; y: -31; z: 2
                        Boule { visible: perso.espece !== "pingouin"; r: perso.salopette ? 8.5 : 11; ry: r * 1.1; teinte: perso.espece === "pere_noel" ? "#2F6B4B" : perso.peau }
                        Trait { visible: perso.espece !== "pingouin"; points: [0, 2, 3, -epaule.modelData * 6, -2, 11]; r: perso.salopette ? 3.4 : 4.6; teinte: perso.espece === "pere_noel" ? "#2F6B4B" : perso.peau }
                        Loader3D { active: perso.enMain !== null; sourceComponent: perso.enMain; onLoaded: if (item.cote !== undefined) item.cote = epaule.modelData }
                    }
                }
            }
        }
        // écharpe
        Tourne { visible: perso.foulard; y: perso.salopette ? 117 : 115; anneau: perso.salopette ? [15.5, 5.5] : [23, 9.5]; teinte: perso.echarpe }
        Node {
            visible: perso.foulard && !perso.salopette
            x: 14; y: 112; z: 22 - perso.vent * 40
            eulerRotation: Qt.vector3d(perso.vent * (118 + Math.sin(perso.t * 17) * 12), 0, 10 + perso.vent * Math.sin(perso.t * 13) * 16 + perso.a.pointe * 0.5)
            Trait { points: [0, 0, 0, 4, -20, 11 * (1 - perso.vent)]; r: 8.5; bout: 8.8; teinte: perso.echarpe }
            Node { x: 4; y: -20; z: 11 * (1 - perso.vent); eulerRotation.x: perso.vent * Math.sin(perso.t * 21) * 26 - perso.a.busteX * 0.6; Trait { points: [0, 0, 0, 0, -22, 6 * (1 - perso.vent)]; r: 8.8; bout: 9.4; teinte: perso.echarpe } }
        }

        // tête
        Node {
            y: (perso.salopette ? 147 : 146) - 26
            scale: perso.salopette ? Qt.vector3d(0.84, 0.88, 0.84) : Qt.vector3d(1, 1, 1)
            pivot: Qt.vector3d(0, -26, 0)
            eulerRotation: Qt.vector3d(perso.a.teteX, perso.a.teteY, perso.a.teteZ)
            Boule { visible: perso.espece !== "casse_noisette"; r: 36; ry: 34; teinte: perso.peau }
            Pave { visible: perso.espece === "casse_noisette"; l: 58; h: 66; p: 54; r: 14; teinte: perso.peau }

            Repeater3D {    // yeux
                model: [-1, 1]
                Node {
                    required property int modelData
                    x: modelData * 13; y: 3; z: perso.espece === "casse_noisette" ? 27 : 32
                    Boule { rx: 4.4 * Math.max(1, perso.visage[0] * 0.85); ry: Math.max(0.7, 5.8 * perso.visage[0] * perso.cligne * perso.yeuxOuverts); rz: 3; teinte: perso.espece === "pain_epice" ? "#FBF6EC" : perso.espece === "pingouin" ? "#10151F" : "#231F20"; poli: 1; z: perso.espece === "pingouin" ? 3 : 0 }
                    Boule { visible: perso.espece !== "pain_epice"; x: 1.4; y: 2.2 * perso.visage[0]; z: perso.espece === "pingouin" ? 5.6 : 2.6; r: perso.cligne < 1 || perso.visage[0] < 0.3 ? 0.01 : 1.3; teinte: "#FFFFFF" }
                    Trait {     // sourcil
                        visible: !["pingouin", "pain_epice", "renne"].includes(perso.espece)
                        points: [-6, 0, 0, 6, 0, 0]; r: perso.espece === "pere_noel" ? 3.4 : 1.9
                        y: 12 + perso.visage[3]; z: 0.5; eulerRotation.z: -modelData * perso.visage[2]
                        teinte: ({ pere_noel: "#F7F5F0", bonhomme_neige: "#2B2A2E" })[perso.espece] ?? "#8A5A3A"
                    }
                    Boule { visible: !["pain_epice", "bonhomme_neige", "pingouin", "renne"].includes(perso.espece); x: modelData * 8; y: -12; z: -4; rx: 6; ry: 4; rz: 3; teinte: "#E99B82" }
                }
            }

            Boule {         // bouche ouverte (cri, rire)
                readonly property real o: Math.max(perso.a.bouche, perso.visage[1] * (perso.expression === "neutre" ? 0 : 1))
                visible: o > 0.08 && !["pingouin", "casse_noisette", "renne"].includes(perso.espece)
                y: perso.espece === "pere_noel" ? -18 : -18.5; z: perso.espece === "pere_noel" ? 34 : 28
                rx: 5 + o * 3; ry: 1 + o * 7.5; rz: 5; teinte: "#6E1C22"
            }
            Node {          // Père Noël : barbe et moustache
                visible: perso.espece === "pere_noel"
                Boule { y: -20; z: 13; rx: 31; ry: 27; rz: 25; teinte: "#F7F5F0" }
                Boule { y: -38; z: 18; rx: 19; ry: 20; rz: 17; teinte: "#F7F5F0" }
                Boule { x: -9; y: -10; z: 35; rx: 12; ry: 6; rz: 6; eulerRotation.z: 16; teinte: "#FFFFFF" }
                Boule { x: 9; y: -10; z: 35; rx: 12; ry: 6; rz: 6; eulerRotation.z: -16; teinte: "#FFFFFF" }
                Boule { y: -4; z: 38; r: 6.5; teinte: "#E39A7C" }
            }
            Node {          // lutin : oreilles et petit nez
                visible: perso.espece === "lutin"
                Trait { points: [31, 0, 0, 44, 5, -2, 60, 14, -6]; r: 9; bout: 2; teinte: perso.peau }
                Trait { points: [-31, 0, 0, -44, 5, -2, -60, 14, -6]; r: 9; bout: 2; teinte: perso.peau }
                Boule { y: -6; z: 36; r: 5; teinte: "#E8A987" }
                Trait { visible: Math.max(perso.a.bouche, perso.visage[1]) < 0.1; points: [-7, -16, 31.5, 0, -19, 32, 7, -16, 31.5]; r: 1.5; teinte: "#A4553F" }
            }
            Node {          // renne : museau, bois, oreilles
                visible: perso.espece === "renne"
                Boule { y: -13; z: 22; rx: 22; ry: 17; rz: 20; teinte: "#D9B48C" }
                Boule { y: -5; z: 42; rx: 9; ry: 8; rz: 8; teinte: "#C9303B"; poli: 0.9 }
                Repeater3D {
                    model: [-1, 1]
                    Node {
                        required property int modelData
                        Trait { points: [modelData * 24, 22, -4, modelData * 40, 42, -6, modelData * 42, 66, -4]; r: 4.6; bout: 3; teinte: "#D8BE96" }
                        Trait { points: [modelData * 38, 40, -6, modelData * 56, 50, -4]; r: 3.8; bout: 2.6; teinte: "#D8BE96" }
                        Boule { x: modelData * 38; y: 8; z: -4; rx: 13; ry: 7; rz: 5; eulerRotation.z: modelData * 20; teinte: perso.peau }
                    }
                }
            }
            Node {          // bonhomme de neige : carotte et sourire de charbon
                visible: perso.neige
                Trait { points: [0, -4, 32, 0, -6, 62]; r: 6; bout: 1.2; teinte: "#E8883A" }
                Repeater3D { model: 5; Boule { required property int index; x: (index - 2) * 6.5; y: -19 + Math.abs(index - 2) * 2.2; z: 29; r: 2.2; teinte: "#2B2A2E" } }
            }
            Node {          // pingouin : masque clair et bec
                visible: perso.espece === "pingouin"
                Boule { x: -12; y: -2; z: 9; rx: 18; ry: 22; rz: 26; teinte: "#F5F3EC" }
                Boule { x: 12; y: -2; z: 9; rx: 18; ry: 22; rz: 26; teinte: "#F5F3EC" }
                Trait { points: [0, -6, 32, 0, -8, 47]; r: 5.4; bout: 1.8; teinte: "#EE9A3A" }
                Node { y: -9; z: 30; eulerRotation.x: 4 + Math.max(perso.a.bouche, perso.visage[1]) * 34; Trait { points: [0, 0, 0, 0, 0, 13]; r: 4.2; bout: 1.6; teinte: "#D9822B" } }
            }
            Node {          // pain d'épice : glaçage
                visible: perso.espece === "pain_epice"
                Trait { points: [-13, -11, 30.5, 0, -18, 32, 13, -11, 30.5]; r: 1.9; teinte: "#FBF6EC" }
                Boule { x: -21; y: -8; z: 27; r: 4; teinte: "#D96C7B" }
                Boule { x: 21; y: -8; z: 27; r: 4; teinte: "#D96C7B" }
            }
            Node {          // casse-noisette : moustache et mâchoire
                visible: perso.espece === "casse_noisette"
                Boule { y: -4; z: 29; r: 5; teinte: "#E39A7C" }
                Trait { points: [-20, -7, 26, -9, -13, 29, 0, -10, 30, 9, -13, 29, 20, -7, 26]; r: 3.4; teinte: "#F7F5F0" }
                Pave { y: -24; z: 22; l: 30; h: 12; p: 14; r: 3; teinte: "#F7F5F0" }
                Repeater3D { model: 4; Pave { required property int index; x: -9 + index * 6; y: -24; z: 29.3; l: 0.9; h: 11; p: 0.8; r: 0.2; teinte: "#8C8378" } }
            }

            Node {          // bonnet : la pointe suit avec un temps de retard
                y: perso.espece === "casse_noisette" ? 24 : 15
                eulerRotation.x: -perso.vent * 12
                Trait { points: [0, 6, -1, 1, 18, -2, 3, 31, -3]; r: 32; bout: 20; teinte: perso.bonnet }
                Tourne { y: 3; anneau: [30, 8.5]; teinte: "#F4F0E8" }
                Node {
                    x: 3; y: 31; z: -3
                    eulerRotation: Qt.vector3d(-perso.vent * (62 + Math.sin(perso.t * 15) * 10), 0, perso.a.pointe)
                    Trait { points: [0, 0, 0, 11, 19, -3, 25, 25, -4]; r: 20; bout: 11; teinte: perso.bonnet }
                    Node {
                        x: 25; y: 25; z: -4; eulerRotation: Qt.vector3d(-perso.vent * 20, 0, perso.a.pointe * 1.3)
                        Trait { points: [0, 0, 0, 14, 0, -2]; r: 11; bout: 7; teinte: perso.bonnet }
                        Boule { x: 22; y: -1; z: -2; r: 11; teinte: "#F7F5F0" }
                    }
                }
            }
        }
        }
    }
}
