import QtQuick
import QtQuick3D
import "trajet.js" as Trajet

// Le traîneau arrive de l'horizon, passe devant les panneaux et repart dans le ciel.
// Chaque élément (rennes, caisse, lutin accroché) suit la même trajectoire avec son retard.
View3D {
    id: scene
    signal cadeauLache(real x, real y)

    readonly property var numeros: ({ traineau: 1 })
    property string numero: ""
    readonly property bool libre: numero === ""
    property int cote: 1                    // 1 : arrive par la gauche, -1 : par la droite
    property real decalage: 0               // chaque passage est un peu différent
    readonly property var ciel: Trajet.construire([[-3600, 1500, -5400], [-2300, 1500, -3300], [-900, 1130, -1500], [-420, 850, -250], [120, 770, 560], [760, 800, 740], [1500, 1080, 640], [3200, 1700, -500]]
        .map(p => [(p[0] + decalage) * cote, p[1] + decalage * 0.12, p[2]]))
    readonly property real echelle: 0.56
    property real d: 0
    property real t: 0
    property real saut: 0
    property var largages: []
    property bool rire: false

    function lancer(nom, secondes = 0) {
        if (nom !== "traineau") return
        d = 0; t = 0; rire = false
        cote = Math.random() < 0.5 ? 1 : -1; decalage = (Math.random() - 0.5) * 500
        largages = Math.random() < 0.6 ? [0.6, 0.72].slice(0, 1 + Math.floor(Math.random() * 2)) : []
        numero = nom
        avancer(1 / 60)                         // place tout le monde avant la première image
        for (let s = 0; s < secondes; s += 1 / 30) avancer(1 / 30)
        pont.jouerSon("traineau_qui_passe")
    }
    function avancer(dt) {
        t += dt
        const ici = Trajet.lieu(ciel, d)
        d += (ici[2] < -900 ? 760 : 430) * dt               // il ralentit en passant devant nous
        const f = d / ciel.longueur
        if (!rire && ici[2] > -500) { rire = true; pont.jouerSon("pere_noel") }      // « Ho ho ho ! »
        placer(caisse, d, 0, 0, 7)
        for (let i = 0; i < 4; i++) placer(rennes.objectAt(i), d + (i < 2 ? 235 : 400) * echelle, (i % 2 ? 34 : -34) * echelle, Math.sin(t * 3 + i * 1.7) * 6, 7)
        placer(lutin, d - 300 * echelle, Math.sin(t * 2.1) * 26, -16 + Math.sin(t * 3.4) * 16, 5)
        if (largages.length && f > largages[0]) { largages = largages.slice(1); const p = mapFrom3DScene(caisse.scenePosition); cadeauLache(p.x, p.y) }
        if (d > ciel.longueur) numero = ""
    }
    function placer(o, dist, lateral, dy, gite) {
        if (!o) return
        const s = Trajet.suivre(ciel, dist), r = s.cap * Math.PI / 180
        o.position = Qt.vector3d(s.x + Math.cos(r) * lateral, s.y + dy + saut + Math.sin(dist * 0.004) * 12, s.z - Math.sin(r) * lateral)
        o.eulerRotation = Qt.vector3d(-s.pente, s.cap, Trajet.borner(-s.virage * 170, -26, 26) + Math.sin(t * 1.3) * 2)
    }
    function toucher(x, y) {
        if (libre) return
        const p = mapFrom3DScene(caisse.scenePosition)
        if (Math.abs(p.x - x) < height * 0.3 && Math.abs(p.y - y) < height * 0.16) { bond.restart(); pont.jouerSon("saut") }
    }

    visible: numero !== ""
    environment: SceneEnvironment { backgroundMode: SceneEnvironment.Transparent; antialiasingMode: SceneEnvironment.MSAA; antialiasingQuality: SceneEnvironment.High }
    camera: Oeil {}
    Studio {}
    FrameAnimation { running: scene.numero !== ""; onTriggered: scene.avancer(Math.min(0.05, frameTime)) }
    SequentialAnimation { id: bond
        NumberAnimation { target: scene; property: "saut"; to: 60; duration: 260; easing.type: Easing.OutQuad }
        NumberAnimation { target: scene; property: "saut"; to: 0; duration: 420; easing.type: Easing.OutBounce } }

    component Element: Node { scale: Qt.vector3d(scene.echelle, scene.echelle, scene.echelle) }
    Node {
        visible: scene.numero !== ""
        Element {
            id: caisse
            Caisse {
                eulerRotation.y: -90; t: scene.t; vent: 0.3
                posture: scene.rire && scene.d < scene.ciel.longueur * 0.86 ? "coucou" : "tire"
                expression: "joie"
                pose: scene.rire ? ({ busteX: Math.sin(scene.t * 15) * 5 - 4, teteX: -10, teteY: 24, bouche: 0.5 + Math.abs(Math.sin(scene.t * 7.5)) * 0.5 }) : ({ busteX: -6, gx: -50, dx: -50 })
            }
        }
        Repeater3D {
            id: rennes
            model: 4
            Element {
                required property int index
                Quadrupede { eulerRotation.y: -90; vivant: false; t: scene.t + index * 0.23; allure: "vol"; nezRouge: index === 3; echarpe: index % 2 ? "#2E7D55" : "#C22A3A" }
            }
        }
        Element {       // il tient la corde à deux mains, à l'horizontale, et regrette
            id: lutin
            Perso { y: 0; z: -110; eulerRotation: Qt.vector3d(80, 0, Math.sin(scene.t * 2.7) * 14); vivant: false; t: scene.t; espece: "lutin"; expression: "peur"; vent: 0.8; chevilles: 0
                pose: ({ gz: 168, dz: 168, gx: 0, dx: 0, gc: 0, dc: 0, gcz: 6, dcz: 6, teteX: -46, busteX: Math.sin(scene.t * 5) * 7, bouche: 1,
                    jgx: Math.sin(scene.t * 9) * 26, jdx: -Math.sin(scene.t * 9) * 26, jgg: 20 + Math.sin(scene.t * 9) * 16, jdg: 20 - Math.sin(scene.t * 9) * 16 }) }
        }
        Corde { r: 1.6; teinte: "#D9C08C"; de: caisse.position.plus(Qt.vector3d(0, 38, 0)); a: lutin.position.plus(Qt.vector3d(0, 2, 0)) }
        Repeater3D { model: 4; Corde { required property int index; r: 1.1
            readonly property Node bete: rennes.count > index ? rennes.objectAt(index) : null
            de: index < 2 ? caisse.position.plus(Qt.vector3d(0, 58, 0)) : (rennes.count > index - 2 && rennes.objectAt(index - 2) ? rennes.objectAt(index - 2).position.plus(Qt.vector3d(0, 58, 0)) : Qt.vector3d(0, 0, 0))
            a: bete ? bete.position.plus(Qt.vector3d(0, 58, 0)) : Qt.vector3d(0, 1, 0) } }
    }
}
