import QtQuick

// Figurine 3D posée dans l'interface (rien à afficher sans carte graphique).
Item {
    id: figure
    property string modele: "lutin"
    property string posture: "coucou"
    property real cap: 0                // orientation, en degrés (0 : de face)
    property real parametre: 0          // force du mouvement (voir monde/poses.js)
    property var reglages: ({})         // autres propriétés de monde/Figurine.qml
    Loader {
        anchors.fill: parent
        Component.onCompleted: if (!Theme.logiciel) setSource("monde/Figurine.qml", Object.assign({
            modele: Qt.binding(() => figure.modele), posture: Qt.binding(() => figure.posture), cap: Qt.binding(() => figure.cap),
            parametre: Qt.binding(() => figure.parametre)
        }, figure.reglages))
    }
}
