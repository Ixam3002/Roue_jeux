import QtQuick
import QtQuick3D

// Boules de Noël 3D suspendues en haut de l'écran, qui tournent et se balancent.
View3D {
    id: vue
    property real px: 0
    property real temps: 0
    NumberAnimation on temps { from: 0; to: Math.PI * 200; duration: 1200000; loops: Animation.Infinite; running: vue.visible }

    environment: SceneEnvironment { backgroundMode: SceneEnvironment.Transparent; antialiasingMode: SceneEnvironment.MSAA; antialiasingQuality: SceneEnvironment.Medium }
    camera: OrthographicCamera { z: 500 }
    DirectionalLight { eulerRotation: Qt.vector3d(-40, 35, 0); brightness: 1.25; ambientColor: "#9AA0C4" }
    DirectionalLight { eulerRotation: Qt.vector3d(5, -60, 0); brightness: 0.9; color: "#A9C6FF" }

    component Motif: Texture {
        property color a
        property color b
        property int genre
        sourceItem: Rectangle { width: 256; height: 128; color: a
            Repeater { model: genre === 0 ? 8 : 0; Rectangle { required property int index; x: index * 32; width: 13; height: 128; color: b } }
            Repeater { model: genre === 1 ? 3 : 0; Rectangle { required property int index; y: 26 + index * 30; width: 256; height: 12; color: b } }
            Repeater { model: genre === 2 ? 18 : 0; Text { required property int index; x: (index % 6) * 43 + (Math.floor(index / 6) % 2) * 20; y: 20 + Math.floor(index / 6) * 30; text: "★"; color: b; font.pixelSize: 26 } } }
    }
    Repeater3D {
        model: [[0.03, 0.42, 54, "#C8172F", "#FFFFFF", 0], [0.325, 0.3, 34, "#F2C14E", "#C8172F", 2], [0.925, 0.22, 34, "#1B7F47", "#F2C14E", 2]]
        Node {          // pivote autour de son point d'accroche, en haut
            id: fil
            required property var modelData
            required property int index
            readonly property real r: modelData[2] * Theme.u
            readonly property real longueur: modelData[1] * vue.height
            x: (modelData[0] - 0.5) * vue.width; y: vue.height / 2
            eulerRotation.z: Math.sin(vue.temps * (0.9 + index * 0.13) + index) * 5 + vue.px * 5
            Model { source: "#Cylinder"; y: -fil.longueur / 2; scale: Qt.vector3d(0.012 * Theme.u, fil.longueur / 100, 0.012 * Theme.u); materials: PrincipledMaterial { baseColor: "#F2C14E" } }
            Model { source: "#Cylinder"; y: -fil.longueur - fil.r * 0.02; scale: Qt.vector3d(fil.r / 170, fil.r / 260, fil.r / 170); materials: PrincipledMaterial { baseColor: "#E8B33C"; roughness: 0.3 } }
            Model {
                source: "#Sphere"; y: -fil.longueur - fil.r
                scale: Qt.vector3d(fil.r / 50, fil.r / 50, fil.r / 50)
                eulerRotation.y: vue.temps * 40 * (fil.index % 2 ? 1 : -1)
                materials: PrincipledMaterial { roughness: 0.22; clearcoatAmount: 0.6; baseColorMap: Motif { a: fil.modelData[3]; b: fil.modelData[4]; genre: fil.modelData[5] } }
            }
        }
    }
}
