import QtQuick

// Le titre ; un lutin farceur peut décrocher ses dernières lettres.
Item {
    id: titre
    property bool casse: false
    readonly property string texte: "La roue de Noël"
    width: rangee.width; height: rangee.height
    Row {
        id: rangee
        Repeater {
            model: titre.texte.split("")
            Texte {
                id: lettre
                required property string modelData
                required property int index
                text: modelData === " " ? " " : modelData
                font.family: Theme.titre; taille: 74; color: ["#FFFFFF", "#FF6476", "#6FE39B", "#FFD568"][index % 4]
                style: Text.Raised; styleColor: "#4B0613"
                transformOrigin: Item.TopLeft
                rotation: titre.casse && index > titre.texte.length - 5 ? 28 + index % 3 * 19 : 0
                Behavior on rotation { SpringAnimation { spring: 2.2; damping: 0.09; epsilon: 0.1 } }
            }
        }
    }
}
