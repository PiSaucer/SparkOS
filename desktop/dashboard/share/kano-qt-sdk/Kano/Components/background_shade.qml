/**
 * BackgroundShade.qml
 *
 * Copyright (C) 2017 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * This component allows an application to have a black translucent layer
 * behind it, shadowing the background to emphasise the app itself.
 */


import QtQuick 2.3


Rectangle {
    id: backgroundShade
    color: "black"
    opacity: 0.5
    z: -5

    anchors.fill: parent

    // Effectively captures and discards mouse events
    // trespassing down to anything behind.
    MouseArea {
        id: mouseCapture
        enabled: true
        hoverEnabled: true

        anchors.fill: parent
    }
}
