import QtQuick

// Décide quand un figurant passe ou quand une petite scène se joue, selon pont.animations :
// 0 aucune, 1 rares, 2 normales, 3 fréquentes, 4 festival.
// Avec --animation NOM (pont.demo), la même animation est rejouée en boucle.
Timer {
    id: animateur
    property bool actif: true
    property var passages: null         // le traîneau, devant les panneaux (Passages.qml)
    property var monde: null
    property var farces: null
    property var etoiles: null
    property var programme: []
    readonly property int niveau: pont.animations
    readonly property bool demo: pont.demo !== ""
    // [première attente, pause minimale, pause maximale], en secondes
    readonly property var rythme: [[0, 0, 0], [60, 180, 300], [20, 75, 135], [8, 22, 40], [1, 2, 5]][niveau]

    readonly property int attente: demo ? 1200 : rythme[0] * 1000
    interval: attente
    running: actif && (demo || niveau > 0)
    repeat: true
    onNiveauChanged: interval = Qt.binding(() => attente)     // on repart du début du rythme choisi
    onTriggered: {
        if (demo) { rejouer(pont.demo); return }
        interval = (rythme[1] + Math.random() * (rythme[2] - rythme[1])) * 1000
        jouer()
    }

    function rejouer(nom) {
        if (!monde || !passages || !passages.libre || !monde.sol.libre || monde.animee || farces.enCours.length || farces.enVol) return
        if (nom === "etoiles") etoiles.lancer()
        else if (nom.startsWith("farce-")) farces.farceur((0.3 + Math.random() * 0.4) * farces.width, farces.height * 0.95, nom.slice(6), true)
        else if (nom === "cadeau") farces.lacher(farces.width * 0.45, -80 * Theme.u)
        else if (nom === "cheminee") monde.visite("pere_noel")
        else if (nom === "livraison") monde.visite("lutin")
        else if (nom === "fenetre") monde.fenetre()
        else if (nom === "traineau") passages.lancer(nom)
        else monde.sol.lancer(nom)
    }
    function jouer() {
        const festival = niveau === 4, hasard = Math.random()
        if (hasard > 0.85) { etoiles.lancer(); if (!festival) return }
        if (!monde || !passages) return
        if (festival && hasard < 0.25 && farces.enCours.length < 2) { farces.lacher((0.15 + Math.random() * 0.7) * farces.width, -80 * Theme.u); return }
        if (farces.enCours.length === 0 && !festival && Math.random() < 0.08) { farces.farceur((0.3 + Math.random() * 0.4) * farces.width, farces.height * 0.95, "", true); return }
        if (passages.libre && Math.random() < 0.2) { passages.lancer("traineau"); return }
        // une seule chose à la fois au sol : une scène chez les habitants, ou un numéro
        if (!monde.sol.libre || monde.occupe) { if (festival && passages.libre) passages.lancer("traineau"); return }
        if (hasard < 0.35 && monde.scene() !== "") return
        if (programme.length === 0) programme = Object.keys(monde.sol.numeros).sort(() => Math.random() - 0.5)
        monde.sol.lancer(programme.pop())
    }
}
