import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Décor 3D de la manche : village, banquise ou royaume des bonbons, et la vie qui s'y passe.
View3D {
    id: monde

    property int ambiance: 0
    property bool anime: true
    readonly property var pal: [
        { sol: "#B8C9E6", brume: "#5F82BC", mont: "#4B6CA6", sapin: "#2F6B4B", colline: "#A9BDE0" },
        { sol: "#B9DAE8", brume: "#5FB0C8", mont: "#5E9DBA", sapin: "#2F6B4B", colline: "#A3CDDF" },
        { sol: "#EBB9CC", brume: "#C77DAE", mont: "#A867A3", sapin: "#6FAE8D", colline: "#DDA3BF" }][ambiance]
    readonly property real e: 0.56              // échelle des habitants
    readonly property var batiments: [maisons, igloos, epices][ambiance]
    readonly property var collines: [[-1500, -1500, 900, 230], [300, -1900, 1300, 260], [1700, -1500, 1000, 250], [-400, -1200, 700, 120]]
    readonly property alias sol: sol
    property bool occupe: false
    readonly property bool animee: occupe || apparition.running
    property real temps: 0                      // horloge du décor : 25 images/s suffisent au repos
    Timer { interval: 40; repeat: true; running: monde.visible; onTriggered: monde.temps += 0.04 }
    property int pret: 0                        // change quand un bâtiment apparaît

    function largeur(z) { return 2 * Math.tan(15 * Math.PI / 180) * (2400 - z) * width / Math.max(1, height) }
    function px(f, z) { return (f - 0.5) * largeur(z) }

    function toucher(x, y) {                    // clic près d'un figurant : il sursaute
        const p = sol.toucher(q => monde.mapFrom3DScene(q))
        if (p && Math.abs(p.x - x) < height * 0.1 && Math.abs(p.y - y) < height * 0.1) sol.bousculer()
    }

    signal ecranTouche

    // --- petites scènes ---
    function scene() {
        if (occupe) return ""
        const n = Math.floor(Math.random() * 3)
        if (n === 0 || ambiance === 1) { fenetre(); return "fenetre" }
        if (n === 1) { visite("pere_noel"); return "pere_noel" }
        visite("lutin"); return "lutin"
    }
    function fenetre(i = -1) {                  // quelqu'un se montre
        const b = batiments.objectAt(i >= 0 ? i : Math.floor(Math.random() * batiments.count))
        if (b) { apparition.cible = b; apparition.restart() }
    }
    function visite(qui) {                      // entre dans une maison ; le Père Noël ressort par la cheminée
        if (occupe || ambiance === 1) return
        occupe = true
        const n = batiments.count, a = qui === "lutin" ? 1 : -1, b = qui === "lutin" ? 2 : Math.random() < 0.6 ? 0 : 1
        visiteur.espece = qui
        trajet.depuis = a >= 0 ? batiments.objectAt(a) : null
        trajet.vers = batiments.objectAt(b)
        trajet.x0 = trajet.depuis ? trajet.depuis.x : px(Math.random() < 0.5 ? 1.06 : -0.06, 210)
        trajet.x1 = trajet.vers.x * (2400 - 210) / (2400 - trajet.vers.z)     // aligné à l'écran malgré la perspective
        trajet.restart()
    }

    environment: SceneEnvironment {
        backgroundMode: SceneEnvironment.Transparent
        antialiasingMode: SceneEnvironment.MSAA; antialiasingQuality: SceneEnvironment.High
        fog: Fog { enabled: true; color: monde.pal.brume; depthEnabled: true; depthNear: 2700; depthFar: 7200; depthCurve: 1.1; density: 0.9 }
    }
    camera: Oeil {}
    Studio { ombres: true }

    Model { source: "#Rectangle"; eulerRotation.x: -90; z: -1500; scale: Qt.vector3d(160, 80, 1); materials: PrincipledMaterial { baseColor: monde.pal.sol; roughness: 0.95; specularAmount: 0.1 } }
    Repeater3D {    // collines
        model: monde.collines
        Boule { required property var modelData; x: modelData[0]; z: modelData[1]; y: -60; rx: modelData[2]; ry: modelData[3]; rz: 500; castsShadows: false; teinte: monde.pal.colline }
    }
    Repeater3D {    // montagnes
        model: [[-2350, 1050, 1200], [-1250, 900, 820], [-250, 1100, 1080], [1050, 1000, 880], [2150, 1150, 1230]]
        Node {
            required property var modelData
            x: modelData[0]; z: -3600; y: -100
            Tourne { castsShadows: false; teinte: monde.pal.mont; profil: [modelData[1], 0, modelData[1] * 0.55, modelData[2] * 0.5, modelData[1] * 0.2, modelData[2] * 0.84, 0, modelData[2]] }
            Tourne { castsShadows: false; lisse: false; teinte: "#F2F6FC"; y: 6; profil: [modelData[1] * 0.42, modelData[2] * 0.63, modelData[1] * 0.2, modelData[2] * 0.85, 0, modelData[2] * 1.01] }
        }
    }
    Repeater3D {    // forêt
        model: monde.ambiance === 1 ? 0 : 30
        SapinNeige {
            required property int index
            readonly property real f: (index * 0.618) % 1
            z: -480 - (index % 5) * 170; x: monde.px(f * 1.1 - 0.05, z); y: sol.hauteur(x, z) - 10
            visible: !Trajet.surUnePiste(x, z, 130)         // les pistes restent dégagées
            readonly property real s: 0.62 + (index * 37 % 10) / 26
            scale: Qt.vector3d(s, s, s); vert: monde.pal.sapin
        }
    }
    Repeater3D { model: [[0.17, 60], [0.978, 70]]
        SapinNeige { required property var modelData; visible: monde.ambiance === 0; z: modelData[1]; x: monde.px(modelData[0], z); scale: Qt.vector3d(0.72, 0.72, 0.72); boules: true } }

    // --- manche 1 : le village ---
    Repeater3D {
        id: maisons
        onObjectAdded: monde.pret++
        model: monde.ambiance === 0 ? [[0.052, "#5B7FA8", 10], [0.39, "#B9603F", -6], [0.66, "#C79A4B", 4], [0.85, "#6F8F6B", -8]] : 0
        Batisse { required property var modelData; z: 30; x: monde.px(modelData[0], z); eulerRotation.y: modelData[2]; mur: modelData[1]; scale: Qt.vector3d(0.52, 0.52, 0.52) }
    }
    // --- manche 2 : la banquise ---
    Repeater3D { model: monde.ambiance === 1 ? [[0.02, -700, 1.5], [0.36, -1000, 1.7], [0.6, -800, 1.2], [0.8, -1100, 1.9], [0.98, -650, 1.4]] : 0
        Glace { required property var modelData; required property int index; graine: index; z: modelData[1]; x: monde.px(modelData[0], z); scale: Qt.vector3d(modelData[2], modelData[2], modelData[2]) } }
    Repeater3D {
        id: igloos
        onObjectAdded: monde.pret++
        model: monde.ambiance === 1 ? [[0.07, 0.72], [0.392, 0.62], [0.84, 0.78]] : 0
        Igloo { required property var modelData; z: 0; x: monde.px(modelData[0], z); scale: Qt.vector3d(modelData[1], modelData[1], modelData[1]) }
    }
    Boule { visible: monde.ambiance === 1; x: monde.px(0.665, 130); z: 130; y: -1; rx: 150; ry: 4; rz: 50; teinte: "#3E9CC0"; poli: 1 }
    Repeater3D { model: monde.ambiance === 1 ? [[0.625, 200, 0.42], [0.7, 200, 0.36], [0.335, 190, 0.4]] : 0
        Perso { required property var modelData; required property int index; z: modelData[1]; x: monde.px(modelData[0], z); scale: Qt.vector3d(modelData[2], modelData[2], modelData[2]); eulerRotation.y: [30, -30, 0][index]; vivant: false; t: monde.temps + index; espece: "pingouin"; habille: false; echarpe: ["#C22A3A", "#2F5FA8", "#D9A441"][index] } }
    // --- manche 3 : le royaume des bonbons ---
    Repeater3D {
        id: epices
        onObjectAdded: monde.pret++
        model: monde.ambiance === 2 ? [[0.06, 10], [0.39, -6], [0.66, 4], [0.86, -8]] : 0
        Batisse { required property var modelData; style: "epice"; mur: "#A9683C"; toit: "#7A4526"; z: 30; x: monde.px(modelData[0], z); eulerRotation.y: modelData[1]; scale: Qt.vector3d(0.52, 0.52, 0.52) }
    }
    Repeater3D { model: monde.ambiance === 2 ? [[0.15, 40, 0.7, "#D96C7B"], [0.475, -20, 0.72, "#7DB99A"], [0.6, -40, 0.72, "#8FB0DD"], [0.81, -40, 0.74, "#E3B04F"], [0.955, 0, 0.86, "#B08BC9"]] : 0
        Friandise { required property var modelData; z: modelData[1]; x: monde.px(modelData[0], z); scale: Qt.vector3d(modelData[2], modelData[2], modelData[2]); teinte: modelData[3] } }
    Repeater3D { model: monde.ambiance === 2 ? [0.165, 0.6, 0.8, 0.945] : 0
        Friandise { required property real modelData; required property int index; canne: true; z: 130; x: monde.px(modelData, z); scale: Qt.vector3d(0.5, 0.5, 0.5); eulerRotation.z: index % 2 ? 6 : -6 } }
    Repeater3D { model: monde.ambiance === 2 ? 14 : 0
        Boule { required property int index; z: 90 + (index % 3) * 40; x: monde.px((index * 0.618) % 1, z); y: 6; r: 13 + index * 7 % 9; poli: 0.6; teinte: ["#E58C9B", "#8FB0DD", "#9CCBA9", "#F0C860", "#B08BC9"][index % 5] } }

    Perso {         // bonhomme de neige du jardin
        z: 190; x: monde.px(0.565, z); visible: monde.ambiance !== 1
        scale: Qt.vector3d(0.5, 0.5, 0.5); vivant: false; t: monde.temps; espece: "bonhomme_neige"; habille: false; bonnet: "#2E7D55"; echarpe: "#C22A3A"; posture: "coucou"
    }

    Sol { id: sol; collines: monde.collines; teinteTraces: Qt.darker(monde.pal.sol, 1.16); onSon: nom => pont.jouerSon(nom); onSilence: nom => pont.arreterSon(nom); onEcran: monde.ecranTouche() }

    // --- le visiteur ---
    Perso {
        id: visiteur
        visible: false
        scale: Qt.vector3d(0.52, 0.52, 0.52)
        bonnet: espece === "pere_noel" ? "#C22A3A" : "#2E7D55"; manteau: bonnet
        foulard: espece !== "pere_noel"
        posture: trajet.immobile ? "coucou" : "marche"
        Colis { visible: visiteur.espece === "lutin"; y: 74; z: 46; c: 46; papier: "#C22A3A" }
        Tourne { visible: visiteur.espece === "pere_noel"; y: 62; z: -46; teinte: "#8A6242"; profil: [0, 0, 34, 6, 42, 34, 32, 68, 14, 82, 20, 92, 0, 92] }
    }
    SequentialAnimation {
        id: trajet
        property Node depuis: null
        property Node vers: null
        property real x0: 0
        property real x1: 0
        property bool immobile: false
        readonly property real cap: x1 > x0 ? 68 : -68
        readonly property real vitesse: 4.4         // ms par unité
        ScriptAction { script: { trajet.immobile = false; visiteur.x = trajet.x0; visiteur.z = trajet.depuis ? 40 : 210; visiteur.eulerRotation.y = trajet.depuis ? 0 : trajet.cap } }
        // sort de la première maison (lutin livreur)
        PropertyAnimation { target: trajet.depuis; property: "porte"; to: 1; duration: trajet.depuis ? 600 : 0 }
        PropertyAction { target: visiteur; property: "visible"; value: true }
        NumberAnimation { target: visiteur; property: "z"; to: 210; duration: trajet.depuis ? 1300 : 0 }
        ParallelAnimation {
            PropertyAnimation { target: trajet.depuis; property: "porte"; to: 0; duration: trajet.depuis ? 600 : 0 }
            NumberAnimation { target: visiteur; property: "eulerRotation.y"; to: trajet.cap; duration: 350 }
        }
        NumberAnimation { target: visiteur; property: "x"; to: trajet.x1; duration: Math.abs(trajet.x1 - trajet.x0) * trajet.vitesse }
        // se retourne vers nous, salue, puis entre
        NumberAnimation { target: visiteur; property: "eulerRotation.y"; to: 0; duration: 300 }
        PropertyAction { target: trajet; property: "immobile"; value: true }
        PropertyAnimation { target: trajet.vers; property: "porte"; to: 1; duration: 900 }
        PauseAnimation { duration: 900 }
        PropertyAction { target: trajet; property: "immobile"; value: false }
        NumberAnimation { target: visiteur; property: "eulerRotation.y"; to: 180; duration: 450 }
        ParallelAnimation {
            NumberAnimation { target: visiteur; property: "z"; to: 40; duration: 1500 }
            NumberAnimation { target: visiteur; property: "x"; to: trajet.vers ? trajet.vers.x : 0; duration: 1500 }
        }
        PropertyAction { target: visiteur; property: "visible"; value: false }
        PropertyAnimation { target: trajet.vers; property: "porte"; to: 0; duration: 600 }
        PropertyAnimation { target: trajet.vers; property: "eclat"; to: 0.2; duration: 200 }
        PropertyAnimation { target: trajet.vers; property: "eclat"; to: 1.5; duration: 500 }
        PropertyAnimation { target: trajet.vers; property: "eclat"; to: 1; duration: 500 }
        ScriptAction { script: { final_.cible = trajet.vers; final_.pere = visiteur.espece === "pere_noel"; final_.restart() } }
    }
    SequentialAnimation {       // le Père Noël pointe par la cheminée ; le lutin, à la fenêtre
        id: final_
        property Node cible: null
        property bool pere: false
        PauseAnimation { duration: 700 }
        NumberAnimation { target: final_.cible; property: final_.pere ? "cheminee" : "occupant"; from: 0; to: 1; duration: 700; easing.type: Easing.OutBack }
        PauseAnimation { duration: 4200 }
        NumberAnimation { target: final_.cible; property: final_.pere ? "cheminee" : "occupant"; to: 0; duration: 500; easing.type: Easing.InQuad }
        ScriptAction { script: monde.occupe = false }
    }
    SequentialAnimation {
        id: apparition
        property Node cible: null
        NumberAnimation { target: apparition.cible; property: monde.ambiance === 1 ? "porte" : "occupant"; from: 0; to: 1; duration: 700; easing.type: Easing.OutBack }
        PauseAnimation { duration: 5000 }
        NumberAnimation { target: apparition.cible; property: monde.ambiance === 1 ? "porte" : "occupant"; to: 0; duration: 500 }
    }
    onAmbianceChanged: { sol.arreter(); trajet.stop(); final_.stop(); apparition.stop(); visiteur.visible = false; occupe = false }

    // --- fumée des cheminées ---
    Repeater3D {
        model: 4
        Volutes {
            required property int index
            readonly property Node b: monde.pret >= 0 ? monde.batiments.objectAt(index) : null
            readonly property real hx: monde.ambiance === 1 ? 40 : 66
            readonly property real a: b ? b.eulerRotation.y * Math.PI / 180 : 0
            visible: b !== null; graine: index; t: monde.temps / 6.2
            x: b ? b.x + (hx * Math.cos(a) - 20 * Math.sin(a)) * b.scale.x : 0
            y: b ? (monde.ambiance === 1 ? 178 : 340) * b.scale.y : 0
            z: b ? b.z - (hx * Math.sin(a) + 20 * Math.cos(a)) * b.scale.z : 0
        }
    }
}
