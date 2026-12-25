import QtQuick
import QtQuick.Particles

ParticleSystem {
    id: systeme
    function lancer(force) { gauche.burst(90 * force); droite.burst(90 * force) }
    ImageParticle { source: "image://noel/confetti"; color: "#FF4D4D"; colorVariation: 1; rotationVariation: 180; rotationVelocity: 200; rotationVelocityVariation: 260; entryEffect: ImageParticle.None }
    component Canon: Emitter {
        id: canon
        property real cap
        enabled: false; y: systeme.height * 0.75; lifeSpan: 4200; lifeSpanVariation: 1400; size: 15 * Theme.u; sizeVariation: 7 * Theme.u
        velocity: AngleDirection { angle: canon.cap; angleVariation: 24; magnitude: 1150 * Theme.u; magnitudeVariation: 480 * Theme.u }
        acceleration: PointDirection { y: 620 * Theme.u }
    }
    Canon { id: gauche; x: 0; cap: -58 }
    Canon { id: droite; x: systeme.width; cap: -122 }
}
