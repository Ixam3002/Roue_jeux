import QtQuick

// Une à trois étoiles filantes qui traversent le ciel, devant les panneaux, sans gêner les clics.
Item {
    id: ciel
    property int enVol: 0
    readonly property bool libre: enVol === 0

    function lancer() {
        if (!libre) return
        const n = 1 + Math.floor(Math.random() * 3), sens = Math.random() < 0.5 ? 1 : -1, pente = 13 + Math.random() * 12
        for (let i = 0; i < n; i++)
            etoile.createObject(ciel, { attente: i * (260 + Math.random() * 300), sens: sens, pente: pente + (Math.random() - 0.5) * 4,
                x0: (sens > 0 ? 0.02 + Math.random() * 0.4 : 0.98 - Math.random() * 0.4) * width, y0: (0.02 + Math.random() * 0.14) * height, taille: i === 0 ? 1 : 0.55 + Math.random() * 0.3 })
        pont.jouerSon("etoile_filante")
    }

    Component {
        id: etoile
        Item {
            id: filante
            property int attente: 0
            property int sens: 1
            property real pente: 18
            property real x0: 0
            property real y0: 0
            property real taille: 1
            property real p: 0                  // avancement, de 0 à 1
            readonly property real trajet: ciel.width * 0.52
            x: x0; y: y0; rotation: sens > 0 ? pente : 180 - pente; transformOrigin: Item.TopLeft
            opacity: Math.min(1, p * 9) * Math.min(1, (1 - p) * 3.2)
            Component.onCompleted: ciel.enVol++
            Component.onDestruction: ciel.enVol--
            Rectangle {                         // traînée
                readonly property real longueur: 330 * Theme.u * filante.taille * Math.min(1, filante.p * 3)
                x: filante.p * filante.trajet - longueur; width: longueur; height: 5 * Theme.u * filante.taille; y: -height / 2; radius: height / 2
                gradient: Gradient { orientation: Gradient.Horizontal
                    GradientStop { position: 0; color: "#00BFD9FF" } GradientStop { position: 0.7; color: "#90DCEBFF" } GradientStop { position: 1; color: "#FFFFFF" } }
            }
            Repeater {                          // poussière d'étoile laissée derrière
                model: 9
                Rectangle {
                    required property int index
                    readonly property real depuis: filante.p - (index + 1) * 0.09
                    visible: depuis > 0
                    width: (4 + index % 3 * 2) * Theme.u * filante.taille; height: width; radius: width / 2; color: index % 2 ? "#FFE9A8" : "#FFFFFF"
                    opacity: Math.max(0, 1 - depuis * 3)
                    x: (index + 1) * 0.09 * filante.trajet; y: ((index % 2 ? 1 : -1) * (5 + depuis * 46) + 2) * Theme.u
                }
            }
            Item {                              // tête : halo et étoile à quatre branches
                x: filante.p * filante.trajet; scale: filante.taille
                Rectangle { anchors.centerIn: parent; width: 46 * Theme.u; height: width; radius: width / 2; color: "#FFF3C4"; opacity: 0.22 }
                Rectangle { anchors.centerIn: parent; width: 24 * Theme.u; height: width; radius: width / 2; color: "#FFF8DD"; opacity: 0.55 }
                Repeater { model: 2; Rectangle { required property int index; anchors.centerIn: parent; width: 40 * Theme.u; height: 5 * Theme.u; radius: height / 2; color: "white"; rotation: index * 90 + filante.p * 220 } }
            }
            SequentialAnimation {
                running: true
                PauseAnimation { duration: filante.attente }
                NumberAnimation { target: filante; property: "p"; to: 1; duration: 1500; easing.type: Easing.InOutSine }
                ScriptAction { script: filante.destroy() }
            }
        }
    }
}
