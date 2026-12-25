import QtQuick
import QtQuick3D

// Maison habitée : porte qui s'ouvre, fenêtres éclairées, cheminée, et un occupant à la fenêtre.
// `style` : chalet ou epice (pain d'épice et glaçage).
Node {
    id: maison
    property string style: "chalet"
    property color mur: "#B9603F"
    property color toit: "#6A3B32"
    property real porte: 0              // 0 : fermée, 1 : grande ouverte
    property real occupant: 0           // 0 : personne, 1 : un lutin salue à la fenêtre
    property real cheminee: 0           // 0 : personne, 1 : le Père Noël sort de la cheminée
    property real eclat: 1
    readonly property bool epice: style === "epice"
    readonly property vector3d fumee: Qt.vector3d(x + 66 * scale.x, y + 352 * scale.y, z - 20)

    Pave { y: 92; l: 224; h: 184; p: 170; r: 10; teinte: maison.mur }
    Model {     // pignon : un cube couché sur l'arête
        source: "#Cube"; y: 176; eulerRotation.z: 45; scale: Qt.vector3d(1.5, 1.5, 1.68)
        materials: PrincipledMaterial { baseColor: maison.mur; roughness: 0.75 }
    }
    Repeater3D {    // toit et neige
        model: [-1, 1]
        Node {
            required property int modelData
            x: modelData * 68; y: 226; eulerRotation.z: -modelData * 45
            Pave { l: 208; h: 15; p: 208; r: 6; teinte: maison.toit }
            Pave { y: 13; l: 200; h: 19; p: 214; r: 9.5; teinte: maison.epice ? "#FCEFF3" : "#F6F9FD" }
        }
    }
    Repeater3D {    // coulures de neige ou de glaçage
        model: 9
        Boule { required property int index; readonly property int s: index < 5 ? -1 : 1; readonly property real d: (index % 5) * 27 + 20
            x: s * d; y: 294 - d * 1.02; z: 104; castsShadows: false; rx: 16; ry: 12 + (index * 7) % 9; rz: 9; teinte: maison.epice ? "#FCEFF3" : "#F6F9FD" }
    }
    Node {          // cheminée
        x: 66; y: 236; z: -20
        Pave { y: 40; l: 46; h: 104; p: 46; r: 4; teinte: maison.epice ? "#8A4B2C" : "#8E4A3C" }
        Pave { y: 94; l: 56; h: 16; p: 56; r: 7; teinte: maison.epice ? "#FCEFF3" : "#F6F9FD" }
        Loader3D { active: maison.cheminee > 0; y: 96 - 190 + maison.cheminee * 128; sourceComponent: Perso { scale: Qt.vector3d(0.7, 0.7, 0.7); espece: "pere_noel"; bonnet: "#C22A3A"; manteau: "#C22A3A"; foulard: false; posture: "coucou" } }
    }
    // porte
    Pave { y: 58; z: 84; l: 76; h: 122; p: 10; r: 5; teinte: maison.epice ? "#FCEFF3" : "#F1E6D2" }
    Pave { y: 56; z: 87; l: 60; h: 112; p: 8; r: 2; teinte: "#3A2418"; lueur: Qt.rgba(0.9 * maison.porte, 0.55 * maison.porte, 0.2 * maison.porte, 1) }
    Node {
        x: -30; y: 56; z: 93; eulerRotation.y: -maison.porte * 105
        Pave { x: 30; l: 58; h: 110; p: 7; r: 3; teinte: maison.epice ? "#D96C7B" : "#2F6B4B" }
        Boule { x: 50; y: -4; z: 6; r: 4; teinte: "#E2B04A"; poli: 0.8 }
        Tourne { x: 30; y: 22; z: 6; eulerRotation.x: 90; anneau: [13, 4.5]; teinte: maison.epice ? "#FCEFF3" : "#3F8A5F" }
        Boule { x: 30; y: 8; z: 10; r: 4.5; teinte: "#C22A3A" }
    }
    Pave { y: 2; z: 108; l: 92; h: 10; p: 44; r: 5; teinte: "#D7DFEA" }
    Repeater3D {    // fenêtres
        model: [-1, 1]
        Node {
            id: fenetre
            required property int modelData
            x: modelData * 76; y: 98; z: 84
            Pave { l: 54; h: 60; p: 10; r: 5; teinte: maison.epice ? "#FCEFF3" : "#F1E6D2" }
            Pave { z: 3; l: 42; h: 48; p: 8; r: 2; teinte: "#FFD88A"; lueur: Qt.rgba(0.62 * maison.eclat, 0.40 * maison.eclat, 0.14 * maison.eclat, 1) }
            Node {      // l'occupant
                visible: fenetre.modelData === 1 && maison.occupant > 0
                y: -38; z: 8; scale: Qt.vector3d(1, Math.max(0.01, maison.occupant), 1)
                Loader3D { active: fenetre.modelData === 1 && maison.occupant > 0; sourceComponent: Perso { scale: Qt.vector3d(0.3, 0.3, 0.24); jambes: false; espece: "lutin"; posture: "coucou" } }
            }
            Pave { visible: fenetre.modelData < 0 || maison.occupant === 0; z: 8; l: 3; h: 48; p: 3; r: 1; teinte: maison.epice ? "#FCEFF3" : "#F1E6D2" }
            Pave { visible: fenetre.modelData < 0 || maison.occupant === 0; z: 8; l: 42; h: 3; p: 3; r: 1; teinte: maison.epice ? "#FCEFF3" : "#F1E6D2" }
            Pave { y: -32; z: 10; l: 62; h: 9; p: 18; r: 4.5; teinte: "#F6F9FD" }
        }
    }
    Boule { y: 226; z: 108; rx: 16; ry: 16; rz: 4; teinte: "#FFD88A"; poli: 0.3 }
    Repeater3D {    // bonbons ou guirlande sur la façade
        model: 11
        Boule { required property int index; readonly property real d: (index - 5) * 19; x: d; y: maison.epice ? 168 : 170 - Math.cos(d / 105 * 1.5) * 9; z: 90; castsShadows: false; r: maison.epice ? 7.5 : 5; poli: 0.7
            teinte: (maison.epice ? ["#D96C7B", "#8CC4A0", "#F0C860", "#9DBBE3"] : ["#D2323E", "#E9C46A", "#4E9F72", "#F4F0E8"])[index % 4] }
    }
}
