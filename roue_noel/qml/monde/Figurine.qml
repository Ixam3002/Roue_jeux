import QtQuick
import QtQuick3D

// Un seul modèle dans une petite vue : en-tête des fenêtres, lutins farceurs, souviens-toi…
View3D {
    id: vue
    property string modele: "lutin"         // une espèce de Perso, renne_trot, lapin, cadeau, traineau, troupeau
    property color bonnet: ({ pere_noel: "#C22A3A", lutin: "#2E7D55", bonhomme_neige: "#C22A3A", pingouin: "#C22A3A" }[modele] ?? "#C22A3A")
    property color manteau: bonnet
    property color echarpe: modele === "bonhomme_neige" ? "#2E7D55" : "#E9E2D3"
    property string posture: "coucou"
    property bool habille: !["pingouin", "bonhomme_neige"].includes(modele)
    property real cap: 0
    property bool salopette: modele === "lutin"
    readonly property bool debout: ["pere_noel", "lutin", "renne", "bonhomme_neige", "pingouin", "pain_epice", "casse_noisette"].includes(modele)
    readonly property bool large: ["traineau", "troupeau"].includes(modele)

    environment: SceneEnvironment { backgroundMode: SceneEnvironment.Transparent; antialiasingMode: SceneEnvironment.MSAA; antialiasingQuality: SceneEnvironment.VeryHigh }
    camera: PerspectiveCamera { fieldOfView: 20; position: Qt.vector3d(0, 122, vue.large ? 760 : 850); eulerRotation.x: 0; fieldOfViewOrientation: PerspectiveCamera.Vertical }
    Studio {}
    Loader3D { active: vue.debout; sourceComponent: Perso { espece: vue.modele; bonnet: vue.bonnet; manteau: vue.manteau; echarpe: vue.echarpe; posture: vue.posture; habille: vue.habille; salopette: vue.salopette; foulard: vue.modele !== "pere_noel" || vue.echarpe.toString() !== "#e9e2d3"; eulerRotation.y: vue.cap } }
    Loader3D { active: vue.modele === "lapin"; sourceComponent: Quadrupede { espece: "lapin"; allure: "bond"; scale: Qt.vector3d(1.7, 1.7, 1.7); eulerRotation.y: -30 } }
    Loader3D { active: vue.modele === "troupeau"; sourceComponent: Node { Repeater3D { model: 3; Quadrupede { required property int index; x: (index - 1) * 210; eulerRotation.y: -25; nezRouge: index === 2; echarpe: ["#2E7D55", "#D9A441", "#C22A3A"][index] } } } }
    Loader3D { active: vue.modele === "traineau"; sourceComponent: Traineau { x: -90; y: 40; scale: Qt.vector3d(0.78, 0.78, 0.78) } }
    Loader3D { active: vue.modele === "cadeau"; sourceComponent: Node { id: n; property real a: 0; NumberAnimation on a { from: 0; to: 360; duration: 9000; loops: Animation.Infinite }
        Colis { y: 30 + Math.abs(Math.sin(n.a / 28)) * 16; c: 130; eulerRotation.y: n.a } } }
}
