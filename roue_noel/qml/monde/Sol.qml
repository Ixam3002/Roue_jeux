import QtQuick
import QtQuick3D

// Numéros joués au sol, dans le décor : ils partagent les ombres, les collines et la profondeur du monde.
Node {
    id: sol
    property var collines: []               // [x, z, rx, ry] ; voir Monde.qml
    readonly property var numeros: ({ ski: 1, luge: 1, ours: 1, rennes: 1, lapins: 1, train: 1, livreurs: 1, famille: 1, boule: 1, bataille: 1, sapin: 1 })
    property string numero: ""
    readonly property bool libre: numero === ""
    readonly property alias gerbe: gerbe
    readonly property alias traces: traces
    property alias teinteTraces: traces.teinte
    property bool ralenti: false
    signal son(string nom)
    signal silence(string nom)
    signal ecran                            // une boule de neige s'écrase sur l'écran

    function hauteur(x, z) {
        let h = 0
        for (const c of collines) {
            const q = 1 - Math.pow((x - c[0]) / c[2], 2) - Math.pow((z - c[1]) / 500, 2)
            if (q > 0) h = Math.max(h, -60 + c[3] * Math.sqrt(q))
        }
        return h
    }
    function lancer(nom, secondes = 0) {        // `secondes` : pour démarrer en cours de route (captures)
        if (!(nom in numeros)) return
        arreter()
        traces.effacer()
        numero = nom
        if (secondes <= 0) avancer(1 / 60)      // place tout le monde avant la première image
        for (let s = 0; s < secondes && numero !== ""; s += 1 / 30) avancer(1 / 30)
        if (nom === "rennes") son("grelot_rennes")
    }
    property bool termine: false
    function arreter() { termine = false; if (numero === "train") silence("tchou_tchou"); numero = "" }
    function toucher(point) {                   // `point` : fonction qui projette à l'écran ; renvoie la position du numéro
        return scene.item ? point(Qt.vector3d(scene.item.lieu.x, scene.item.lieu.y + 60, scene.item.lieu.z)) : null
    }
    function bousculer() { if (scene.item) scene.item.toucher() }
    function avancer(dt) {
        if (scene.item) scene.item.avancer(dt)
        gerbe.avancer(dt); traces.avancer(dt)
        if (termine) arreter()      // seulement ici : le numéro ne doit pas disparaître pendant son propre calcul
    }

    FrameAnimation { running: sol.numero !== "" || traces.age < sol.finTraces; onTriggered: sol.avancer(Math.min(0.05, frameTime)) }
    property real finTraces: 0
    onNumeroChanged: if (numero === "") finTraces = traces.age + 12      // laisse les traces s'effacer

    Gerbe { id: gerbe }
    Traces { id: traces }
    Component { id: ski; NumeroSki { sol: sol_ } }
    Component { id: luge; NumeroLuge { sol: sol_ } }
    Component { id: ours; NumeroOurs { sol: sol_ } }
    Component { id: boule; NumeroBoule { sol: sol_ } }
    Component { id: bataille; NumeroBataille { sol: sol_ } }
    Component { id: sapin; NumeroSapin { sol: sol_ } }
    Component { id: cortege; NumeroCortege { sol: sol_; troupe: sol_.numero } }
    readonly property var sol_: sol
    Loader3D {
        id: scene
        active: sol.numero !== ""
        sourceComponent: ({ ski: ski, luge: luge, ours: ours, boule: boule, bataille: bataille, sapin: sapin })[sol.numero] ?? cortege
        onLoaded: item.fini.connect(() => sol.termine = true)
    }
}
