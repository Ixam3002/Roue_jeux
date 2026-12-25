import QtQuick
import QtQuick3D

// Éclairage commun : une lumière chaude de face, une froide à contre-jour.
Node {
    property bool ombres: false
    property real force: 1
    DirectionalLight { eulerRotation: Qt.vector3d(-38, 28, 0); color: "#FFF1DD"; brightness: 1.05 * parent.force; ambientColor: "#5E647C"; castsShadow: parent.ombres; shadowMapQuality: Light.ShadowMapQualityMedium; shadowFactor: 45; softShadowQuality: Light.PCF8; pcfFactor: 6; shadowBias: 8 }
    DirectionalLight { eulerRotation: Qt.vector3d(-20, -150, 0); color: "#A9C6FF"; brightness: 0.75 * parent.force }
    DirectionalLight { eulerRotation: Qt.vector3d(10, -40, 0); color: "#FFD9C2"; brightness: 0.22 * parent.force }
}
