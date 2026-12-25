import QtQuick
import QtQuick3D

// Les figurants qui traversent l'écran, devant les panneaux. Un seul numéro à la fois.
View3D {
    id: scene
    signal cadeauLache(real x, real y)

    readonly property var numeros: ({       // [durée (ms), hauteur, x de départ/arrivée]
        traineau: [15000, 730, 1750], ski: [9000, 0, 1450], luge: [8500, 0, 1450], ours: [26000, 0, 1500],
        rennes: [13000, 0, 1500], lapins: [14000, 0, 1500], train: [17000, 0, 1750], livreurs: [21000, 0, 1500],
        famille: [25000, 0, 1500]
    })
    property string numero: ""
    property real t: 0
    property real saut: 0
    property var largages: []
    readonly property real portee: numero ? numeros[numero][2] * Math.max(0.7, width / Math.max(1, height) / 1.78) : 0
    readonly property real sx: -portee + 2 * portee * t

    function lancer(nom, depart = 0) {
        course.stop()
        numero = nom
        largages = nom === "traineau" && Math.random() < 0.6 ? [0.42, 0.62].slice(0, 1 + Math.floor(Math.random() * 2)) : []
        course.from = depart; course.duration = numeros[nom][0] * (1 - depart)
        t = depart
        course.start()
        if (nom === "traineau") pont.jouerSon("traineau_qui_passe")
        else if (nom === "rennes") pont.jouerSon("grelot_rennes")
    }
    function toucher(x, y) {        // clic à côté d'un figurant : il saute
        if (!numero) return
        const p = mapFrom3DScene(piste.scenePosition)
        if (Math.abs(p.x - x) < height * 0.16 && Math.abs(p.y - y) < height * 0.2) bond.restart()
    }

    visible: numero !== ""
    environment: SceneEnvironment { backgroundMode: SceneEnvironment.Transparent; antialiasingMode: SceneEnvironment.MSAA; antialiasingQuality: SceneEnvironment.High }
    camera: Oeil {}
    Studio {}
    NumberAnimation { id: course; target: scene; property: "t"; to: 1; onFinished: scene.numero = "" }
    SequentialAnimation { id: bond
        NumberAnimation { target: scene; property: "saut"; to: 1; duration: 260; easing.type: Easing.OutQuad }
        NumberAnimation { target: scene; property: "saut"; to: 0; duration: 420; easing.type: Easing.OutBounce } }
    onTChanged: if (largages.length && t > largages[0]) {
        largages = largages.slice(1)
        const p = mapFrom3DScene(piste.scenePosition)
        cadeauLache(p.x, p.y)
    }

    Node {
        id: piste
        x: scene.sx; z: 330
        y: (scene.numero ? scene.numeros[scene.numero][1] : 0) + scene.saut * 90
        scale: Qt.vector3d(0.6, 0.6, 0.6)

        Loader3D { active: scene.numero === "traineau"; sourceComponent: Node { y: Math.sin(scene.t * 14) * 34; eulerRotation.z: Math.cos(scene.t * 14) * 3; Traineau { x: -60 } } }
        Loader3D { active: scene.numero === "ski"; sourceComponent: Node {
            id: skieur
            readonly property real v: Math.sin(scene.t * 26)
            z: v * 70; eulerRotation: Qt.vector3d(0, 90 + Math.cos(scene.t * 26) * 22, 0)
            Node { eulerRotation: Qt.vector3d(14, 0, skieur.v * 13)
                Perso { y: 7; espece: "pere_noel"; bonnet: "#C22A3A"; manteau: "#C22A3A"; foulard: false; posture: "porte" }
                Repeater3D { model: [-1, 1]; Node { required property int modelData
                    Trait { points: [modelData * 18, 5, -92, modelData * 18, 4, 76, modelData * 18, 12, 104, modelData * 18, 28, 118]; r: 5; teinte: "#E2B04A"; poli: 0.5 }
                    Trait { points: [modelData * 40, 98, 58, modelData * 56, 6, -26]; r: 2.2; teinte: "#D7DFEA" } } }
            }
            Poudreuse { x: 0; z: -110 } } }
        Loader3D { active: scene.numero === "luge"; sourceComponent: Node {
            y: scene.t > 0.45 && scene.t < 0.6 ? Math.sin((scene.t - 0.45) / 0.15 * Math.PI) * 120 : 0
            eulerRotation.z: scene.t > 0.45 && scene.t < 0.6 ? Math.cos((scene.t - 0.45) / 0.15 * Math.PI) * 14 : Math.sin(scene.t * 60) * 1.5
            Pave { y: 34; l: 170; h: 12; p: 70; r: 5; teinte: "#B98553" }
            Repeater3D { model: [-1, 1]; Node { required property int modelData; z: modelData * 30
                Trait { points: [-92, 6, 0, 70, 6, 0, 104, 18, 0, 110, 42, 0]; r: 5; teinte: "#C22A3A"; poli: 0.5 }
                Trait { points: [-50, 8, 0, -50, 30, 0]; r: 4; teinte: "#B98553" } Trait { points: [44, 8, 0, 44, 30, 0]; r: 4; teinte: "#B98553" } } }
            Perso { x: -34; y: -4; eulerRotation.y: 64; espece: "pingouin"; habille: false; posture: "assis"; echarpe: "#D9A441" }
            Perso { x: 22; y: 10; scale: Qt.vector3d(0.7, 0.7, 0.7); eulerRotation.y: 60; espece: "pingouin"; habille: false; posture: "bras_leves"; bonnet: "#2E7D55" }
            Poudreuse { x: -120; eulerRotation.y: 90 } } }
        Loader3D { active: scene.numero === "ours"; sourceComponent: Node {
            Quadrupede { espece: "ours"; echarpe: "#2F5FA8"; scale: Qt.vector3d(1.15, 1.15, 1.15) }
            Perso { x: -24; y: 128 + Math.abs(Math.sin(scene.t * 109)) * 4; scale: Qt.vector3d(0.52, 0.52, 0.52); eulerRotation.y: 55; espece: "pingouin"; habille: false; posture: "assis" } } }
        Loader3D { active: scene.numero === "rennes"; sourceComponent: Node {
            Quadrupede { nezRouge: true } Quadrupede { x: -230; z: -60; echarpe: "#2E7D55" }
            Quadrupede { x: -390; z: 30; scale: Qt.vector3d(0.66, 0.66, 0.66); echarpe: "#D9A441" } } }
        Loader3D { active: scene.numero === "lapins"; sourceComponent: Node {
            Quadrupede { espece: "lapin"; allure: "bond" } Quadrupede { x: -110; z: 40; espece: "lapin"; allure: "bond"; scale: Qt.vector3d(0.8, 0.8, 0.8); echarpe: "#2E7D55" }
            Quadrupede { x: -200; z: -20; espece: "lapin"; allure: "bond"; scale: Qt.vector3d(0.7, 0.7, 0.7); echarpe: "#D9A441" } } }
        Loader3D { active: scene.numero === "train"; sourceComponent: Train { scale: Qt.vector3d(1.1, 1.1, 1.1) } }
        Loader3D { active: scene.numero === "livreurs"; sourceComponent: Node {      // deux lutins et un paquet trop grand
            Colis { y: 118 + Math.sin(scene.t * 150) * 5; c: 150; papier: "#2F5FA8"; ruban: "#F4F0E8"; eulerRotation.z: Math.sin(scene.t * 75) * 4 }
            Repeater3D { model: [-1, 1]; Perso { required property int modelData; x: modelData * 52; y: -8; scale: Qt.vector3d(0.78, 0.78, 0.78); eulerRotation.y: 68; posture: "marche"; bonnet: modelData > 0 ? "#2E7D55" : "#C22A3A"; manteau: bonnet; t: modelData } }
            Perso { x: 220; scale: Qt.vector3d(0.86, 0.86, 0.86); eulerRotation.y: 66; espece: "casse_noisette"; posture: "marche"; bonnet: "#2F5FA8"; manteau: "#C22A3A"; echarpe: "#D9A441" } } }
        Loader3D { active: scene.numero === "famille"; sourceComponent: Node {
            Repeater3D { model: [[120, 1, "#C22A3A"], [0, 0.9, "#2E7D55"], [-100, 0.55, "#D9A441"], [-170, 0.5, "#2F5FA8"]]
                Perso { required property var modelData; x: modelData[0]; scale: Qt.vector3d(modelData[1], modelData[1], modelData[1]); eulerRotation.y: 64; espece: "pingouin"; habille: false; posture: "marche"; bonnet: modelData[2]; echarpe: modelData[2] } } } }
    }
}
