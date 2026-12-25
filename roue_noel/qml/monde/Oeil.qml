import QtQuick
import QtQuick3D

// Caméra commune au décor et aux figurants : même cadrage, donc même échelle.
PerspectiveCamera {
    position: Qt.vector3d(0, 420, 2400)
    eulerRotation.x: 2.7
    fieldOfView: 30
    clipNear: 50
    clipFar: 9000
}
