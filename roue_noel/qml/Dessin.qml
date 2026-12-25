import QtQuick

// Personnage animé dessiné par dessins.py / dessins_rigolos.py (12 images).
Item {
    id: sprite

    required property string nom
    property bool actif: true
    property bool miroir: false
    property int cadence: 90            // millisecondes par image

    // nom : [largeur, hauteur, finesse]
    readonly property var tailles: ({
        renne: [215, 130, 2], pingouin: [130, 150, 2], lapin: [110, 120, 2], bonhomme: [150, 190, 2],
        lutin: [170, 170, 2], cadeau: [170, 170, 2], traineau: [470, 170, 1.5], traineau_lutin: [580, 210, 1.5], lutin_farceur: [150, 190, 2], ours_polaire: [260, 210, 2],
        luge_pingouin: [210, 150, 2], ski_pere_noel: [230, 200, 2], lutin_jongleur: [190, 250, 2],
        lutin_ballon: [170, 300, 2], lutin_coucou: [120, 130, 2], renne_skate: [230, 170, 2],
        sapin_coureur: [170, 230, 2], dinde_parachute: [200, 270, 2], baleine: [360, 230, 1.5],
        ovni: [260, 330, 1.5], pointeur: [140, 170, 2], cadeau_ruban: [60, 60, 2]
    })
    readonly property var t: tailles[nom]
    readonly property real proportion: t[1] / t[0]

    width: t[0] * Theme.u
    height: width * proportion

    Loader {
        anchors.fill: parent
        sourceComponent: Theme.logiciel ? simple : anime
    }
    Component {
        id: anime
        AnimatedSprite {
            source: "image://noel/planche/" + sprite.nom + "/" + sprite.t[2]
            frameCount: 12
            frameWidth: sprite.t[0] * sprite.t[2]
            frameHeight: sprite.t[1] * sprite.t[2]
            frameDuration: sprite.cadence
            interpolate: false
            running: sprite.actif && sprite.visible
            transform: Scale { origin.x: sprite.width / 2; xScale: sprite.miroir ? -1 : 1 }
        }
    }
    Component {
        id: simple
        Image {
            property int vue: 0
            source: "image://noel/vue/" + sprite.nom + "/" + sprite.t[2] + "/" + vue
            mirror: sprite.miroir
            Timer { interval: 120; repeat: true; running: sprite.actif && sprite.visible; onTriggered: parent.vue = (parent.vue + 1) % 12 }
        }
    }
}
