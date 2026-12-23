/**
 * TopBar.qml
 *
 * Copyright (C) 2017 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * An application Top Bar with title text, and Minimise, Maximise, Close buttons.
 *
 * It is meant to be used as a template and was written minimalistically, i.e.
 * has only things that are used momentarily. Expand as needed.
 */


import QtQuick 2.3

import Kano.Fonts 1.0 as Fonts
import Kano.Colors 1.0 as Colors


Rectangle {
    signal minimise(var mouse)
    signal maximise(var mouse)
    signal close(var mouse)

    property var text: ''
    property bool minimiseVisible: true
    property bool maximiseVisible: true
    property bool closeVisible: true

    id: root
    height: 30
    color: Colors.KanoPalette.white

    // Top bar text (generally the App Name)
    Fonts.H5 {
        text: root.text
        color: Colors.KanoPalette.black
        anchors.centerIn: root
    }

    // TODO: use a ImageButtonTemplate for the following buttons:

    // Minimise button
    Rectangle {
        id: minimise
        color: Colors.KanoPalette.white
        width: 18
        height: 18
        visible: minimiseVisible
        anchors.verticalCenter: root.verticalCenter
        anchors.right: maximise.left
        anchors.rightMargin: 10

        MouseArea {
            anchors.fill: minimise
            onClicked: {
                root.minimise(mouse)
            }
        }
    }

    // Maximise button
    Rectangle {
        id: maximise
        color: Colors.KanoPalette.white
        width: 18
        height: 18
        visible: maximiseVisible
        anchors.verticalCenter: root.verticalCenter
        anchors.right: close.left
        anchors.rightMargin: 10

        MouseArea {
            anchors.fill: maximise
            onClicked: {
                root.maximise(mouse)
            }
        }
    }

    // Close button
    Rectangle {
        id: close
        color: Colors.KanoPalette.white
        width: 18
        height: 18
        visible: closeVisible
        anchors.verticalCenter: root.verticalCenter
        anchors.right: root.right
        anchors.rightMargin: 10

        Image {
            id: closeImage
            anchors.fill: parent
            source: 'close.png'
        }

        MouseArea {
            hoverEnabled: true
            anchors.fill: close

            onClicked: {
                root.close(mouse)
            }
            onEntered: {
                parent.color = Colors.KanoPalette.kano_black
            }
            onExited: {
                parent.color = Colors.KanoPalette.white
            }
        }
    }
}
