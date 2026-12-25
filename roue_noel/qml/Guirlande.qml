import QtQuick
import QtQuick.Shapes

// Guirlande lumineuse en festons.
Item {
    id: guirlande
    property int festons: Math.max(3, Math.round(width / (230 * Theme.u)))
    property int pas: 0
    readonly property real creux: 34 * Theme.u
    readonly property int parFeston: 6
    function hauteur(t) { return creux * 4 * t * (1 - t) }

    height: creux + 26 * Theme.u
    Shape {
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: "#1D6B40"; strokeWidth: 4 * Theme.u; fillColor: "transparent"
            PathPolyline { path: { const l = []; const n = guirlande.festons * 14; for (let i = 0; i <= n; i++) l.push(Qt.point(guirlande.width * i / n, guirlande.hauteur(i / 14 % 1))); return l } }
        }
    }
    Repeater {
        model: guirlande.festons * guirlande.parFeston
        Item {
            id: ampoule
            required property int index
            readonly property real t: (index % guirlande.parFeston + 0.5) / guirlande.parFeston
            readonly property bool allumee: (index + guirlande.pas) % 3 !== 0
            readonly property color teinte: ["#FF3B4E", "#3BE07A", "#FFD23F", "#FFFFFF"][index % 4]
            x: guirlande.width * (index + 0.5) / (guirlande.festons * guirlande.parFeston); y: guirlande.hauteur(t)
            Image { visible: ampoule.allumee; source: "image://noel/bouffee"; width: 62 * Theme.u; height: width; x: -width / 2; y: 12 * Theme.u - height / 2; opacity: 0.35 }
            Rectangle { x: -4 * Theme.u; width: 8 * Theme.u; height: 7 * Theme.u; color: "#1D6B40" }
            Rectangle { x: -7 * Theme.u; y: 5 * Theme.u; width: 14 * Theme.u; height: 20 * Theme.u; radius: width / 2; color: ampoule.allumee ? ampoule.teinte : Qt.darker(ampoule.teinte, 2.6) }
        }
    }
    Timer { interval: 520; running: guirlande.visible; repeat: true; onTriggered: guirlande.pas++ }
}
