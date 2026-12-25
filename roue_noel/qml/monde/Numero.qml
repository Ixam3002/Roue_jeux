import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Base d'un numéro : `avancer(dt)` est appelé à chaque image, `fini()` termine.
Node {
    id: numero
    required property var sol               // Sol.qml : hauteur(x, z), gerbe, traces
    property int piste: Trajet.tirerPiste()     // d'où l'on arrive : 0 centre, 1 gauche, 2 droite
    readonly property var points: Trajet.PISTES[piste]
    readonly property real xe: points[points.length - 1][0]     // arrivée au premier plan
    readonly property int sens: xe > 300 ? -1 : 1       // vers où il reste de la place (1 : droite)
    property real t: 0
    property real saut: 0                   // petit bond quand on clique dessus
    property var lieu: ({ x: 0, y: 0, z: 0 })       // pour savoir où cliquer
    signal fini
    function avancer(dt) {}
    function pente(x, z, cap) {             // inclinaison du terrain dans la direction du cap, en degrés
        const a = cap * Math.PI / 180, dx = Math.sin(a) * 25, dz = Math.cos(a) * 25
        return Math.atan2(sol.hauteur(x + dx, z + dz) - sol.hauteur(x - dx, z - dz), 50) * 180 / Math.PI
    }
    function toucher() { bond.restart(); sol.son("saut") }
    SequentialAnimation { id: bond
        NumberAnimation { target: numero; property: "saut"; to: 60; duration: 240; easing.type: Easing.OutQuad }
        NumberAnimation { target: numero; property: "saut"; to: 0; duration: 380; easing.type: Easing.OutBounce } }
}
