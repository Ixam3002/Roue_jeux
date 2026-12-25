import QtQuick

// Manche 1 : le village sous la neige.
Item {
    id: decor
    property real sol: 0
    readonly property real u: Theme.u

    Repeater {
        model: [[0.02, 40, 74, "#1C7A48"], [0.2, 66, 62, "#237E55"], [0.33, 58, 84, "#1C7A48"], [0.47, 50, 66, "#2B8A5C"], [0.63, 66, 82, "#1C7A48"], [0.78, 60, 60, "#237E55"], [0.95, 54, 88, "#1C7A48"]]
        Sapin {
            required property var modelData
            guirlande: false; vert: modelData[3]
            width: modelData[2] * decor.u
            x: modelData[0] * decor.width; y: decor.sol - (modelData[1] - 22) * decor.u - height
        }
    }
    Repeater {
        model: [[0.005, 150, "#3E6FA8", 10], [0.385, 162, "#A8432F", 8], [0.545, 124, "#7A4B9C", 20], [0.632, 160, "#B4622D", 8], [0.8, 128, "#3F8A62", 20], [0.915, 150, "#A8432F", 10]]
        Maison {
            required property var modelData
            required property int index
            graine: index; mur: modelData[2]
            width: modelData[1] * decor.u
            x: modelData[0] * decor.width; y: decor.sol - height - modelData[3] * decor.u + 22 * decor.u
        }
    }
}
