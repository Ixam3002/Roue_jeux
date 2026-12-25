import QtQuick

// Cadeaux jetés du traîneau : à l'atterrissage, un lutin farceur en sort et dérègle l'interface.
// Rien ne touche à la partie : tout est réparé au bout de quelques secondes, ou en cliquant le lutin.
Item {
    id: farces

    required property Item scores
    required property Item enigme
    required property Item roue
    required property Item titre
    property bool permis: true          // pas de farce pendant une fenêtre ou un mini-jeu
    property var enCours: []            // genres déjà pris par un lutin

    readonly property var rires: ["Hi hi hi !", "Pas moi !", "Oups…", "C'était déjà cassé !", "Joyeux bazar !"]

    function lacher(x, y) { cadeau.createObject(farces, { x: x, depart: y }) }

    function choisir() {                // une farce possible, ou "" s'il n'y en a pas
        const p = titre.visible ? ["ampoules", "titre", "neige"] : ["ampoules", "neige"]
        if (pont.enPartie && pont.joueurs.length > 1) p.push("score", "score")
        if (pont.enPartie && enigme.lettresVisibles().length) p.push("lettre", "lettre")
        const libres = p.filter(g => !enCours.includes(g) && (pont.enPartie || g === "neige"))
        return libres.length ? libres[Math.floor(Math.random() * libres.length)] : ""
    }
    function farceur(x, y, genre = "") {
        const g = genre || choisir()
        if (!g || !permis) return null
        enCours = enCours.concat([g])
        return lutin.createObject(farces, { x0: x, y0: y, genre: g })
    }

    Component {
        id: cadeau
        Item {
            id: colis
            property real depart: 0
            readonly property real arrivee: farces.height - 70 * Theme.u
            Dessin {
                id: boite
                nom: "cadeau_ruban"; width: 58 * Theme.u; x: -width / 2
                NumberAnimation on y { from: colis.depart; to: colis.arrivee; duration: 1900; easing.type: Easing.OutBounce; onFinished: ouverture.start() }
                NumberAnimation on rotation { from: -200; to: 0; duration: 1300; easing.type: Easing.OutQuad }
            }
            SequentialAnimation {
                id: ouverture
                NumberAnimation { target: boite; property: "scale"; to: 1.5; duration: 260; easing.type: Easing.InQuad }
                ScriptAction { script: farces.farceur(colis.x, colis.arrivee) }
                NumberAnimation { target: boite; property: "scale"; to: 0; duration: 180 }
                ScriptAction { script: colis.destroy() }
            }
        }
    }

    Component {
        id: lutin
        Item {
            id: coquin
            property string genre
            property real x0: 0
            property real y0: 0
            property point cible: Qt.point(farces.width / 2, farces.height / 2)
            property real vol: 0        // 0 : au sol, 1 : sur la cible
            property bool agit: false
            property bool fuit: false
            property int ligne: -1
            property var tuile: null

            x: x0 + (cible.x - x0) * vol
            y: y0 + (cible.y - y0) * vol - Math.sin(vol * Math.PI) * 190 * Theme.u

            function viser() {
                if (genre === "score") { ligne = Math.floor(Math.random() * pont.joueurs.length); return farces.scores.place(ligne) }
                if (genre === "lettre") { const l = farces.enigme.lettresVisibles(); tuile = l[Math.floor(Math.random() * l.length)]; return farces.enigme.place(tuile) }
                if (genre === "ampoules") return farces.roue.mapToItem(null, farces.roue.width * 0.86, farces.roue.height * 0.24)
                if (genre === "titre") return farces.titre.mapToItem(null, farces.titre.width * 0.8, farces.titre.height * 0.6)
                return Qt.point((0.3 + Math.random() * 0.4) * farces.width, farces.height * 0.72)
            }
            function deregler(oui) {
                agit = oui
                if (genre === "score") farces.scores.farce = oui ? ligne : -1
                else if (genre === "lettre") farces.enigme.farce = oui ? tuile : null
                else if (genre === "ampoules") farces.roue.panne = oui
                else if (genre === "titre") farces.titre.casse = oui
                else if (oui) boules.lancer()
            }
            function deguerpir(attrape) {
                if (fuit) return
                fuit = true
                sejour.stop(); arrivee.stop()
                deregler(false)
                if (attrape) { bulle.text = "Aïe ! D'accord, je répare…"; pont.jouerSon("grelot_rennes") }
                depart.start()
            }
            Component.onCompleted: { cible = viser(); arrivee.start() }
            Component.onDestruction: farces.enCours = farces.enCours.filter(g => g !== coquin.genre)
            Connections { target: farces; function onPermisChanged() { if (!farces.permis) coquin.deguerpir(false) } }

            Dessin {
                id: corps
                nom: "lutin_farceur"; width: 82 * Theme.u; x: -width / 2; y: -height * 0.86
                scale: 0
                transform: Rotation { id: vrille; origin.x: corps.width / 2; origin.y: corps.height / 2; axis { x: 0; y: 1; z: 0.3 } }
                MouseArea { anchors.fill: parent; hoverEnabled: true; onContainsMouseChanged: pont.survoler(containsMouse); Component.onDestruction: if (containsMouse) pont.survoler(false); onClicked: coquin.deguerpir(true) }
            }
            Rectangle {
                visible: coquin.agit || coquin.fuit
                x: Math.max(8 * Theme.u - coquin.x, Math.min(corps.width * 0.3, farces.width - coquin.x - width - 8 * Theme.u)); y: corps.y - height * 0.8
                width: bulle.implicitWidth + 24 * Theme.u; height: 36 * Theme.u; radius: height / 2; color: "white"
                Texte { id: bulle; anchors.centerIn: parent; wrapMode: Text.NoWrap; taille: 17; color: "#4B2A7B"; text: farces.rires[Math.floor(Math.random() * farces.rires.length)] }
            }
            SequentialAnimation {
                id: arrivee
                NumberAnimation { target: corps; property: "scale"; to: 1; duration: 350; easing.type: Easing.OutBack }
                PauseAnimation { duration: 350 }
                ParallelAnimation {
                    NumberAnimation { target: coquin; property: "vol"; to: 1; duration: 950; easing.type: Easing.InOutQuad }
                    NumberAnimation { target: vrille; property: "angle"; from: 0; to: 720; duration: 950 }
                }
                ScriptAction { script: { coquin.deregler(true); sejour.start() } }
            }
            Timer { id: sejour; interval: 9000; onTriggered: coquin.deguerpir(false) }
            SequentialAnimation {
                id: depart
                PauseAnimation { duration: 700 }
                ParallelAnimation {
                    NumberAnimation { target: coquin; property: "y0"; to: farces.height + 260 * Theme.u; duration: 1 }
                    NumberAnimation { target: coquin; property: "vol"; to: 0; duration: 900; easing.type: Easing.InQuad }
                    NumberAnimation { target: vrille; property: "angle"; to: 1440; duration: 900 }
                }
                ScriptAction { script: coquin.destroy() }
            }
        }
    }

    Item {      // boules de neige écrasées sur la vitre
        id: boules
        anchors.fill: parent
        function lancer() { impacts.model = 0; impacts.model = 6 }
        Repeater {
            id: impacts
            model: 0
            Item {
                id: impact
                required property int index
                x: (0.12 + Math.random() * 0.76) * boules.width; y: (0.12 + Math.random() * 0.5) * boules.height
                scale: 0
                Repeater {
                    model: 11
                    Rectangle {
                        required property int index
                        readonly property real a: index * 0.63
                        readonly property real r: index === 0 ? 0 : (34 + (index % 3) * 17) * Theme.u
                        width: (index === 0 ? 96 : 26 + (index % 4) * 11) * Theme.u; height: width; radius: width / 2
                        x: Math.cos(a) * r - width / 2; y: Math.sin(a) * r - height / 2; color: index % 2 ? "#FFFFFF" : "#EDF4FF"
                    }
                }
                SequentialAnimation {
                    running: true
                    PauseAnimation { duration: impact.index * 260 }
                    NumberAnimation { target: impact; property: "scale"; from: 0; to: 1; duration: 140; easing.type: Easing.OutBack }
                    PauseAnimation { duration: 900 }
                    ParallelAnimation {
                        NumberAnimation { target: impact; property: "y"; to: boules.height + 200 * Theme.u; duration: 2600; easing.type: Easing.InCubic }
                        NumberAnimation { target: impact; property: "opacity"; to: 0; duration: 2600; easing.type: Easing.InQuad }
                    }
                }
            }
        }
    }
}
