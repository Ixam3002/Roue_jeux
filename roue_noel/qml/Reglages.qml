import QtQuick
import QtQuick.Controls.Basic

// Son et plein écran, dans un petit panneau sous l'engrenage.
Panneau {
    id: reglages
    signal ferme
    function envoyer() { pont.reglerSon(actif.checked, musique.value, effets.value) }

    width: 380 * Theme.u; height: colonne.height + 60 * Theme.u
    teinte: "#0F5A36"; neige: false
    transformOrigin: Item.TopRight
    NumberAnimation on scale { from: 0; to: 1; duration: 350; easing.type: Easing.OutBack }
    MouseArea { anchors.fill: parent; z: -1 }

    component Volume: Slider {
        id: volume
        width: parent.width; height: 34 * Theme.u
        background: Rectangle { y: (parent.height - height) / 2; width: parent.width; height: 10 * Theme.u; radius: height / 2; color: "#40000000"
            Rectangle { width: volume.visualPosition * parent.width; height: parent.height; radius: height / 2; color: Theme.or } }
        handle: Rectangle { x: volume.visualPosition * (volume.width - width); y: (volume.height - height) / 2; width: 28 * Theme.u; height: width; radius: width / 2; color: "white"; border { width: 4 * Theme.u; color: Theme.rouge } }
    }
    Column {
        id: colonne
        anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 28 * Theme.u }
        spacing: 12 * Theme.u
        Texte { width: parent.width; text: "Réglages"; font.family: Theme.titre; taille: 38; color: Theme.or }
        Bouton { id: actif; checkable: true; checked: pont.sonActif; width: parent.width; text: checked ? "Son activé" : "Son coupé"; couleur: checked ? Theme.sapin : Theme.gris; onToggled: reglages.envoyer() }
        Texte { text: "Musique : " + Math.round(musique.value * 100) + " %"; taille: 20 }
        Volume { id: musique; value: pont.volumeMusique; onMoved: reglages.envoyer() }
        Texte { text: "Effets : " + Math.round(effets.value * 100) + " %"; taille: 20 }
        Volume { id: effets; value: pont.volumeEffets; onMoved: reglages.envoyer() }
        Texte { text: "Animations : " + ["aucune", "rares", "normales", "fréquentes", "festival !"][pont.animations]; taille: 20 }
        Volume { from: 0; to: 4; stepSize: 1; snapMode: Slider.SnapAlways; value: pont.animations; onMoved: pont.reglerAnimations(value) }
        Bouton { width: parent.width; text: pont.pleinEcran ? "Quitter le plein écran (F11)" : "Plein écran (F11)"; taille: 21; couleur: "#2563C9"; onClicked: pont.basculerPleinEcran() }
        Bouton { width: parent.width; text: "Fermer"; couleur: Theme.gris; onClicked: reglages.ferme() }
    }
}
