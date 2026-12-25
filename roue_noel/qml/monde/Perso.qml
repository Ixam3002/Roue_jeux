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
    readonly property bool marche: posture === "marche"
    readonly property real pas: marche ? Math.sin(t * 7) : 0
    readonly property real souffle: Math.sin(t * 2.2)

    NumberAnimation on t { running: perso.vivant && perso.visible; from: 0; to: 628.318; duration: 628318; loops: Animation.Infinite }

    // Bras : un angle de base par posture (rejoint en douceur) plus un balancement continu.
    function ecart(cote) {                  // écartement, en degrés (0 : le long du corps)
        switch (posture) {
        case "coucou": return cote > 0 ? 142 : 8
        case "bras_leves": return 150
        case "saute": return 130
        case "surprise": return 128
        case "lance": return cote > 0 ? 150 : 40
        case "rire": return 32
        case "furtif": return 24
        case "porte": case "tire": return 4
        default: return 9
        }
    }
    function battement(cote) {
        switch (posture) {
        case "coucou": return cote > 0 ? Math.sin(t * 6) * 13 : 0
        case "saute": return Math.sin(t * 5) * 9
        case "surprise": return Math.sin(t * 30) * 8
        case "porte": case "tire": return 0
        default: return souffle * 2
        }
    }
    readonly property real avant: ({ porte: -78, tire: -92, rire: -52, furtif: -58 })[posture] ?? 0
    function balancement(cote) {            // vers l'avant (négatif) ou l'arrière
        switch (posture) {
        case "tire": return Math.sin(t * 14) * 6
        case "rire": return Math.sin(t * 18) * 6
        case "furtif": return Math.sin(t * 5 + cote) * 12
        case "marche": return -pas * cote * 26
        default: return 0
        }
    }
    readonly property real buste: posture === "tire" ? -24 : posture === "rire" ? -4 : posture === "furtif" ? 15 : posture === "surprise" ? -8 : marche ? 4 : 0
    property real busteDoux: buste
    Behavior on busteDoux { NumberAnimation { duration: 110 } }

    Node {
        id: corps
        y: posture === "saute" ? 8 + Math.abs(Math.sin(perso.t * 3.6)) * 26 : perso.marche ? Math.abs(perso.pas) * 5 : 0
        eulerRotation: Qt.vector3d(perso.busteDoux + (perso.posture === "rire" ? Math.sin(perso.t * 16) * 8 : 0), 0, perso.posture === "penche" ? 15 : perso.marche ? perso.pas * 2.5 : 0)

        // jambes
        Repeater3D {
            model: perso.neige || !perso.jambes ? 0 : [-1, 1]
            Node {
                required property int modelData
                x: modelData * 17 * perso.fin; y: 52
                eulerRotation.x: perso.posture === "assis" ? -82 + Math.sin(perso.t * 5 + modelData) * 14 : perso.posture === "furtif" ? Math.sin(perso.t * 5) * modelData * 26 : perso.pas * modelData * 30
                Trait { points: [0, 0, 0, 0, -34, 0]; r: perso.salopette ? 10.5 : 13; bout: perso.salopette ? 9.5 : 12; teinte: perso.salopette ? perso.manteau : perso.jambe }
                Tourne { visible: perso.salopette; y: -33; anneau: [8.5, 3]; teinte: Qt.lighter(perso.manteau, 1.35) }
                Pave { y: -44; z: 7; l: perso.espece === "pingouin" ? 34 : perso.salopette ? 20 : 27; h: perso.salopette ? 14 : 17; p: perso.salopette ? 34 : 42; r: 8.5; teinte: perso.pied }
            }
        }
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
        // bras
        Repeater3D {
            model: [-1, 1]
            Node {
                required property int modelData
                x: modelData * (perso.salopette ? 23 : 30); y: perso.salopette ? 106 : 103
                property real ecart: perso.ecart(modelData)
                property real avant: perso.avant
                Behavior on ecart { NumberAnimation { duration: 150; easing.type: Easing.OutQuad } }
                Behavior on avant { NumberAnimation { duration: 150; easing.type: Easing.OutQuad } }
                eulerRotation: Qt.vector3d(avant + perso.balancement(modelData), 0, modelData * (ecart + perso.battement(modelData)))
                Trait { points: [0, 0, 0, modelData * 7, -22, 1, modelData * 8, -44, 5]; r: perso.salopette ? 8 : 11.5; bout: perso.salopette ? 7.5 : 10.5; teinte: perso.salopette ? perso.chemise : perso.habille ? perso.manteau : perso.peau }
                Tourne { visible: perso.habille; x: modelData * 8; y: -43; z: 5; anneau: perso.salopette ? [6.5, 3] : [9, 4]; teinte: perso.salopette ? "#C9503F" : "#F4F0E8" }
                Boule { x: modelData * 8; y: -55; z: 6; r: perso.salopette ? 8.5 : 11.5; teinte: perso.espece === "pere_noel" ? "#2F6B4B" : perso.peau }
            }
        }
        // écharpe
        Tourne { visible: perso.foulard; y: perso.salopette ? 117 : 115; anneau: perso.salopette ? [15.5, 5.5] : [23, 9.5]; teinte: perso.echarpe }
        Trait { visible: perso.foulard && !perso.salopette; points: [14, 112, 22, 19, 94, 35, 18, 70, 44]; r: 8.5; bout: 9.5; teinte: perso.echarpe }

        // tête
        Node {
            y: perso.salopette ? 147 : 146
            scale: perso.salopette ? Qt.vector3d(0.84, 0.88, 0.84) : Qt.vector3d(1, 1, 1)
            eulerRotation.z: perso.posture === "coucou" ? -5 + perso.souffle * 2 : perso.souffle * 1.5
            Boule { visible: perso.espece !== "casse_noisette"; r: 36; ry: 34; teinte: perso.peau }
            Pave { visible: perso.espece === "casse_noisette"; l: 58; h: 66; p: 54; r: 14; teinte: perso.peau }

            Repeater3D {    // yeux
                model: [-1, 1]
                Node {
                    required property int modelData
                    x: modelData * 13; y: 3; z: perso.espece === "casse_noisette" ? 27 : 32
                    Boule { rx: 4.4; ry: perso.t % 4.3 < 0.14 ? 0.7 : 5.8; rz: 3; teinte: perso.espece === "pain_epice" ? "#FBF6EC" : perso.espece === "pingouin" ? "#10151F" : "#231F20"; poli: 1; z: perso.espece === "pingouin" ? 3 : 0 }
                    Boule { visible: !["pain_epice", "bonhomme_neige", "pingouin", "renne"].includes(perso.espece); x: modelData * 8; y: -12; z: -4; rx: 6; ry: 4; rz: 3; teinte: "#E99B82" }
                }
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
                Trait { points: [-7, -16, 31.5, 0, -19, 32, 7, -16, 31.5]; r: 1.5; teinte: "#A4553F" }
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
                Trait { points: [0, -8, 32, 0, -10, 46]; r: 6; bout: 2; teinte: "#EE9A3A" }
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

            Node {          // bonnet
                y: perso.espece === "casse_noisette" ? 24 : 15
                Trait { points: [0, 6, -1, 2, 30, -3, 16, 52, -6, 38, 56, -8]; r: 32; bout: 7; teinte: perso.bonnet }
                Tourne { y: 3; anneau: [30, 8.5]; teinte: "#F4F0E8" }
                Boule { x: 48; y: 54; z: -9; r: 11; teinte: "#F7F5F0" }
            }
        }
    }
}
