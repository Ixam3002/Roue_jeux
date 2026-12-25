import QtQuick

// Décide quand un figurant passe ou quand une petite scène se joue, selon pont.animations :
// 0 aucune, 1 rares, 2 normales, 3 fréquentes, 4 festival.
// Avec --animation NOM (pont.demo), la même animation est rejouée en boucle.
Timer {
    id: animateur
    property bool actif: true
    property var pistes: []             // les couches de figurants (Passages.qml)
    property var monde: null
    property var farces: null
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
        const piste = pistes[0]
        if (!monde || !piste.libre || monde.animee || farces.enCours.length || farces.enVol) return
        if (nom.startsWith("farce-")) farces.farceur(farces.width * 0.5, farces.height - 120 * Theme.u, nom.slice(6))
        else if (nom === "cadeau") farces.lacher(farces.width * 0.45, -80 * Theme.u)
        else if (nom === "cheminee") monde.visite("pere_noel")
        else if (nom === "livraison") monde.visite("lutin")
        else if (nom === "fenetre") monde.fenetre()
        else piste.item.lancer(nom)
    }
    function jouer() {
        const festival = niveau === 4, hasard = Math.random()
        if (!monde) return
        if (festival && hasard < 0.25 && farces.enCours.length < 2) { farces.lacher((0.15 + Math.random() * 0.7) * farces.width, -80 * Theme.u); return }
        if (hasard < 0.45 && monde.scene() !== "") return           // une petite scène chez les habitants
        const piste = pistes.find(p => p.libre)
        if (!piste) return
        if (programme.length === 0) programme = Object.keys(piste.item.numeros).sort(() => Math.random() - 0.5)
        const deja = pistes.filter(p => p.item).map(p => p.item.numero)
        const choix = Math.random() < 0.25 ? "traineau" : programme.pop()
        if (!deja.includes(choix)) piste.item.lancer(choix)
    }
}
