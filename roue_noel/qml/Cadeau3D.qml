import QtQuick
import QtQuick3D

// Cadeau en vraie 3D : `tremble` le secoue, `boum` (0 à 1) le fait exploser.
View3D {
    id: vue

    property real chute: 0          // 0 : en l'air, 1 : posé
    property real tremble: 0
    property real boum: 0
    readonly property real gravite: 900 * boum * boum

    environment: SceneEnvironment { backgroundMode: SceneEnvironment.Transparent; antialiasingMode: SceneEnvironment.MSAA; antialiasingQuality: SceneEnvironment.High }
    PerspectiveCamera { position: Qt.vector3d(0, 175, 620); eulerRotation.x: -14; fieldOfView: 48 }
    DirectionalLight { eulerRotation: Qt.vector3d(-42, 34, 0); brightness: 1.3; color: "#FFF3DC"; ambientColor: "#6A6F8F" }
    DirectionalLight { eulerRotation: Qt.vector3d(-15, -50, 0); brightness: 0.7; color: "#C9D8FF" }
    PointLight { position: Qt.vector3d(0, 20, 0); brightness: 60 * Math.max(0, 1 - vue.boum * 2) * (vue.boum > 0 ? 1 : 0); color: "#FFE08A" }

    PrincipledMaterial { id: papier; roughness: 0.42; clearcoatAmount: 0.5
        baseColorMap: Texture { sourceItem: Rectangle { width: 256; height: 256; color: "#C8172F"
            Repeater { model: 25; Text { required property int index; x: (index % 5) * 54 + 6; y: Math.floor(index / 5) * 52 + 2; text: index % 2 ? "★" : "●"; color: index % 2 ? "#F2C14E" : "#F9D9DE"; font.pixelSize: index % 2 ? 34 : 20 } } } } }
    PrincipledMaterial { id: ruban; baseColor: "#F2C14E"; roughness: 0.4; clearcoatAmount: 0.4 }

    component Eclat: Model {        // morceau qui part dans la direction `dir`
        property vector3d base: Qt.vector3d(0, 0, 0)
        property vector3d dir: Qt.vector3d(0, 1, 0)
        property real toupie: 500
        source: "#Cube"
        position: Qt.vector3d(base.x + dir.x * vue.boum * 760, base.y + dir.y * vue.boum * 760 - vue.gravite * 0.55, base.z + dir.z * vue.boum * 760)
        eulerRotation: Qt.vector3d(vue.boum * toupie, vue.boum * toupie * 0.7, vue.boum * toupie * 0.4)
    }

    Node {
        id: boite
        y: -40 + 520 * (1 - vue.chute)
        x: Math.sin(vue.tremble * 90) * 9 * vue.tremble
        eulerRotation: Qt.vector3d(Math.sin(vue.tremble * 70) * 5 * vue.tremble, 28 + vue.tremble * 40, Math.cos(vue.tremble * 80) * 7 * vue.tremble)
        readonly property real gonfle: vue.boum > 0 ? 1 : 1 + vue.tremble * 0.16
        scale: Qt.vector3d(gonfle, gonfle, gonfle)

        Eclat { base: Qt.vector3d(0, -20, 78); dir: Qt.vector3d(0.1, 0.35, 1); scale: Qt.vector3d(1.6, 1.4, 0.05); materials: papier }
        Eclat { base: Qt.vector3d(0, -20, -78); dir: Qt.vector3d(-0.2, 0.5, -1); scale: Qt.vector3d(1.6, 1.4, 0.05); materials: papier }
        Eclat { base: Qt.vector3d(78, -20, 0); dir: Qt.vector3d(1, 0.4, 0.1); scale: Qt.vector3d(0.05, 1.4, 1.6); materials: papier }
        Eclat { base: Qt.vector3d(-78, -20, 0); dir: Qt.vector3d(-1, 0.45, 0.2); scale: Qt.vector3d(0.05, 1.4, 1.6); materials: papier }
        Repeater3D {    // rubans verticaux
            model: [[0, 82], [0, -82], [82, 0], [-82, 0]]
            Eclat { required property var modelData
                base: Qt.vector3d(modelData[0], -20, modelData[1]); dir: Qt.vector3d(modelData[0] / 70, 0.8, modelData[1] / 70); toupie: 900
                scale: modelData[0] ? Qt.vector3d(0.04, 1.42, 0.3) : Qt.vector3d(0.3, 1.42, 0.04); materials: ruban }
        }
        Node {          // couvercle et nœud
            y: vue.boum * 900 - vue.gravite * 0.35 + (vue.boum > 0 ? 0 : Math.abs(Math.sin(vue.tremble * 60)) * 16 * vue.tremble)
            eulerRotation: Qt.vector3d(vue.boum * 420, vue.boum * 260, vue.boum * 150)
            Model { source: "#Cube"; y: 62; scale: Qt.vector3d(1.76, 0.3, 1.76); materials: papier }
            Model { source: "#Cube"; y: 63; scale: Qt.vector3d(1.79, 0.31, 0.3); materials: ruban }
            Model { source: "#Cube"; y: 63; scale: Qt.vector3d(0.3, 0.31, 1.79); materials: ruban }
            Repeater3D { model: 4; Model { required property int index; source: "#Sphere"; y: 98; x: 32 * Math.cos(index * Math.PI / 2 + 0.8); z: 32 * Math.sin(index * Math.PI / 2 + 0.8); eulerRotation.y: -(index * 90 + 45); scale: Qt.vector3d(0.62, 0.34, 0.26); materials: ruban } }
            Model { source: "#Sphere"; y: 96; scale: Qt.vector3d(0.26, 0.26, 0.26); materials: ruban }
        }
        Repeater3D {    // surprises : cubes, boules et cônes multicolores
            model: vue.boum > 0 ? 70 : 0
            Eclat {
                required property int index
                readonly property real a: index * 2.399
                readonly property real h: 0.15 + ((index * 37) % 100) / 80
                readonly property real t: 0.1 + (index % 5) * 0.045
                source: ["#Cube", "#Sphere", "#Cone"][index % 3]
                dir: Qt.vector3d(Math.cos(a) * (0.35 + (index % 7) / 8), h, Math.sin(a) * (0.35 + (index % 6) / 7)); toupie: 700 + index * 13
                scale: Qt.vector3d(t, t, t)
                materials: PrincipledMaterial { baseColor: ["#FF4D4D", "#F2C14E", "#2FB8C6", "#4CC96B", "#B46BE0", "#FFFFFF"][index % 6]; roughness: 0.35; clearcoatAmount: 0.8 }
            }
        }
    }
}
