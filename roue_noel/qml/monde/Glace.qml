import QtQuick
import QtQuick3D

// Iceberg taillé dans des cônes et pavés.
Node {
    id: glace
    property int graine: 0
    Repeater3D { model: [[0, 0, 120, 210], [92, 10, 84, 130], [-96, 20, 92, 150], [34, 50, 76, 90]]
        Tourne { required property var modelData; required property int index; lisse: false; x: modelData[0]; z: modelData[1]; eulerRotation.y: index * 40 + glace.graine * 31; scale: Qt.vector3d(1, 1, 0.72)
            teinte: index % 2 ? "#D8ECF7" : "#EDF6FC"; poli: 0.35
            profil: [modelData[2], -10, modelData[2] * 0.86, modelData[3] * 0.34, modelData[2] * 0.56, modelData[3] * 0.62, modelData[2] * 0.3, modelData[3] * 0.92, 0, modelData[3]] } }
}
