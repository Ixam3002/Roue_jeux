import QtQuick
import QtQuick3D
import "poses.js" as Poses

// Lutin d'un numéro : `joue(nom)` choisit un mouvement de poses.js, `avancer(dt)` le fait vivre.
Node {
    id: lutin
    property color couleur: "#2E7D55"
    property color bandana: "#D9A441"
    property alias expression: corps.expression
    property alias vent: corps.vent
    property alias chevilles: corps.chevilles
    property alias corps: corps
    property alias enMain: corps.enMain
    property string mouvement: ""
    property real depuis: 0
    property real parametre: 0
    property real cadence: 1
    scale: Qt.vector3d(0.52, 0.52, 0.52)

    function joue(nom, humeur = "neutre", p = 0) {
        if (nom !== mouvement) { mouvement = nom; depuis = 0 }
        corps.expression = humeur; parametre = p
    }
    function avancer(dt) {
        depuis += dt
        corps.pose = mouvement === "" ? ({}) : ["vise"].includes(mouvement) ? Poses[mouvement](parametre) : ["tire", "pendu", "charge", "course"].includes(mouvement) ? Poses[mouvement](corps.t * cadence, parametre || (mouvement === "course" || mouvement === "charge" ? 1 : 0)) : Poses[mouvement](depuis)
        corps.t += dt
    }
    Perso { id: corps; espece: "lutin"; vivant: false; raideur: 17; t: Math.random() * 6; bonnet: lutin.couleur; manteau: lutin.couleur; echarpe: lutin.bandana }
}
