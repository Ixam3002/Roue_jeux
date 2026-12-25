pragma Singleton
import QtQuick

// Couleurs, polices et unité de taille communes : tout est proportionnel à la fenêtre.
QtObject {
    id: theme

    property real largeur: 1600
    property real hauteur: 900
    readonly property bool logiciel: pont.logiciel      // sans carte graphique : ni 3D ni particules

    readonly property bool portrait: largeur < hauteur * 1.15
    readonly property real u: portrait ? Math.min(largeur / 900, hauteur / 1400)
                                       : Math.min(largeur / 1600, hauteur / 900)

    readonly property color nuit: "#0A1836"
    readonly property color verre: "#C4101F45"
    readonly property color verreClair: "#26FFFFFF"
    readonly property color rouge: "#C8172F"
    readonly property color sapin: "#1B7F47"
    readonly property color or: "#F2C14E"
    readonly property color neige: "#F7FBFF"
    readonly property color brume: "#FFE3D3"
    readonly property color gris: "#51617A"

    readonly property FontLoader titreLoader: FontLoader { source: "../polices/MountainsOfChristmas-Bold.ttf" }
    readonly property FontLoader texteLoader: FontLoader { source: "../polices/Fredoka.ttf" }
    readonly property string titre: titreLoader.name
    readonly property string texte: texteLoader.name

    function encre(couleur) {           // texte lisible sur une couleur donnée
        const c = Qt.color(couleur)
        return 0.299 * c.r + 0.587 * c.g + 0.114 * c.b > 0.6 ? "#24170A" : "#FFFFFF"
    }
}
