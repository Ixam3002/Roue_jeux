import QtQuick
import QtQuick.Particles

// Fumée de cheminée ; hoquet() en crache un gros paquet.
ParticleSystem {
    id: fumee
    property real force: 1
    readonly property real opacite: 0.24

    function hoquet() { emetteur.burst(60) }

    ImageParticle {
        source: "image://noel/bouffee"
        color: Qt.rgba(0.80 * fumee.opacite, 0.84 * fumee.opacite, 0.92 * fumee.opacite, 1)    // couleur prémultipliée
        alpha: fumee.opacite
        entryEffect: ImageParticle.Fade
        rotationVariation: 180
        rotationVelocityVariation: 18
    }
    Emitter {
        id: emetteur
        width: 8 * Theme.u
        height: 2
        emitRate: 7 * fumee.force
        lifeSpan: 6500
        lifeSpanVariation: 1500
        startTime: 6500
        size: 20 * Theme.u
        endSize: 118 * Theme.u
        sizeVariation: 8 * Theme.u
        velocity: AngleDirection { angle: 278; angleVariation: 13; magnitude: 40 * Theme.u; magnitudeVariation: 9 * Theme.u }
        acceleration: PointDirection { x: 5 * Theme.u; xVariation: 5 * Theme.u }
    }
}
