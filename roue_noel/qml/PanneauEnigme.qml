import QtQuick

Panneau {
    id: panneau
    teinte: "#0F5A36"

    property var farce: null            // [mot, lettre] cachée par un lutin farceur (affichage seulement)
    function lettresVisibles() {
        const l = []
        mots.forEach((m, i) => m.forEach((c, k) => { if (c.visible && !c.signe) l.push([i, k]) }))
        return l
    }
    function place(q) {
        const p = pavage.places[q[0]] ?? [0, 0], c = pavage.cote
        return zone.mapToItem(null, p[0] + (q[1] + 0.5) * c * 1.08, p[1] + c * 0.5)
    }

    readonly property var mots: pont.enigme.mots ?? []
    readonly property var proposees: pont.enigme.proposees ?? []
    readonly property var pavage: calculer(mots.map(m => m.length), zone.width, zone.height)

    function calculer(longueurs, largeur, hauteur) {     // plus grande case qui tient, sans couper les mots
        for (let c = Math.min(66 * Theme.u, hauteur); c > 8; c -= 1) {
            const pas = c * 1.08, espace = c * 0.55, lignes = []
            let ligne = [], x = 0
            longueurs.forEach((n, i) => {
                if (ligne.length && x + n * pas > largeur) { lignes.push([ligne, x - espace]); ligne = []; x = 0 }
                ligne.push([i, x]); x += n * pas + espace
            })
            lignes.push([ligne, x - espace])
            const h = lignes.length * c * 1.22
            if (h > hauteur || Math.max(0, ...lignes.map(l => l[1])) > largeur) continue
            const places = []
            lignes.forEach((l, n) => l[0].forEach(m => places[m[0]] = [(largeur - l[1]) / 2 + m[1], (hauteur - h) / 2 + n * c * 1.22]))
            return { cote: c, places: places }
        }
        return { cote: 8, places: [] }
    }

    Texte {
        id: titre
        anchors { top: parent.top; left: parent.left; right: parent.right; topMargin: 22 * Theme.u }
        text: "L'énigme"; font.family: Theme.titre; taille: 42; color: Theme.or
    }
    Rectangle {
        id: theme
        anchors { top: titre.bottom; horizontalCenter: parent.horizontalCenter; topMargin: 4 * Theme.u }
        width: Math.min(parent.width - 30 * Theme.u, texteTheme.implicitWidth + 40 * Theme.u); height: 40 * Theme.u; radius: height / 2
        color: Theme.rouge; border { width: 1.5 * Theme.u; color: Theme.or }
        Texte { id: texteTheme; anchors.centerIn: parent; wrapMode: Text.NoWrap; text: pont.enigme.theme ?? ""; taille: 21 }
    }
    Item {
        id: zone
        anchors { top: theme.bottom; bottom: lettres.top; left: parent.left; right: parent.right; margins: 18 * Theme.u }
        Repeater {
            model: panneau.mots.length
            Item {
                id: mot
                required property int index
                readonly property var place: panneau.pavage.places[index] ?? [0, 0]
                x: place[0]; y: place[1]
                Repeater {
                    model: (panneau.mots[mot.index] ?? []).length
                    Item {
                        id: tuile
                        required property int index
                        readonly property var l: (panneau.mots[mot.index] ?? [])[index] ?? ({ visible: false, signe: false, lettre: "" })
                        readonly property real c: panneau.pavage.cote
                        readonly property bool volee: panneau.farce !== null && panneau.farce[0] === mot.index && panneau.farce[1] === index
                        property real tour: l.visible && !volee ? 180 : 0
                        Behavior on tour { SequentialAnimation { PauseAnimation { duration: tuile.index * 70 } NumberAnimation { duration: 650; easing.type: Easing.OutBack } } }
                        x: index * c * 1.08; width: c; height: c * 1.1
                        transform: Rotation { origin.x: tuile.width / 2; origin.y: tuile.height / 2; axis { x: 0; y: 1; z: 0 } angle: tuile.tour }
                        Rectangle {     // dos : papier cadeau
                            visible: !tuile.l.signe && tuile.tour < 90
                            anchors.fill: parent; radius: tuile.c * 0.16
                            gradient: Gradient { GradientStop { position: 0; color: "#E43A50" } GradientStop { position: 1; color: "#9C1027" } }
                            border { width: 1.2 * Theme.u; color: "#90F2C14E" }
                            Rectangle { anchors.horizontalCenter: parent.horizontalCenter; width: tuile.c * 0.13; height: parent.height; color: Theme.or }
                            Rectangle { anchors.verticalCenter: parent.verticalCenter; height: tuile.c * 0.13; width: parent.width; color: Theme.or }
                        }
                        Rectangle {     // face : la lettre
                            visible: tuile.tour >= 90 && tuile.l.visible
                            anchors.fill: parent; radius: tuile.c * 0.16
                            color: tuile.l.signe ? "transparent" : "#FFF9EA"
                            border { width: tuile.l.signe ? 0 : 1.5 * Theme.u; color: Theme.or }
                            transform: Scale { origin.x: tuile.width / 2; xScale: -1 }
                            Texte { anchors.centerIn: parent; text: tuile.l.lettre; color: tuile.l.signe ? Theme.or : "#3A2310"; font.pixelSize: tuile.c * 0.78; poids: 700 }
                        }
                    }
                }
            }
        }
    }
    Column {
        id: lettres
        anchors { bottom: proposer.top; left: parent.left; right: parent.right; margins: 16 * Theme.u }
        spacing: 4 * Theme.u
        Texte { width: parent.width; text: panneau.proposees.length ? "Lettres déjà proposées" : "Aucune lettre proposée"; taille: 17; color: Theme.brume }
        Flow {
            anchors.horizontalCenter: parent.horizontalCenter
            readonly property int parLigne: 13
            width: Math.min(parent.width, Math.min(panneau.proposees.length, parLigne) * 31 * Theme.u)
            spacing: 4 * Theme.u
            Repeater {
                model: panneau.proposees
                Rectangle {
                    required property string modelData
                    width: 27 * Theme.u; height: width; radius: 8 * Theme.u; color: Theme.verreClair
                    Texte { anchors.centerIn: parent; text: parent.modelData; taille: 17 }
                }
            }
        }
    }
    Bouton {
        id: proposer
        anchors { bottom: parent.bottom; horizontalCenter: parent.horizontalCenter; bottomMargin: 20 * Theme.u }
        text: "Proposer la réponse"
        couleur: Theme.rouge
        focusPolicy: Qt.NoFocus
        enabled: !pont.occupe && !pont.tourne
        onClicked: pont.proposer()
    }
}
