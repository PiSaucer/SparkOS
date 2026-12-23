import QtQuick 2.3

import Kano.Fonts 1.0 as KanoFonts
import Kano.Components 1.0 as Components
import KanoAppLauncher 1.0 as KanoAppLauncher


Rectangle {
    id: pane
    property var app_data: KanoAppLauncher.AppData.app_data
    property int margins: 10

    color: app_data.left_color

    states: [
        State {
            name: 'vertical'
            PropertyChanges {
                target: make_button
                anchors.right: pane.right
            }
            PropertyChanges {
                target: play_button
                anchors.left: pane.left
                anchors.top: make_button.bottom
            }
        },
        State {
            name: 'horizontal'
            PropertyChanges {
                target: make_button
                anchors.right: pane.horizontalCenter
                height: Math.max(play_button.implicitHeight, implicitHeight)
            }
            PropertyChanges {
                target: play_button
                anchors.topMargin: 0
                anchors.top: make_button.top
                height: Math.max(make_button.implicitHeight, implicitHeight)
                anchors.left: pane.horizontalCenter
            }
        },
        State {
            name: 'make-only'
            extend: 'horizontal'
            PropertyChanges {
                target: make_button
                description: true
            }
            PropertyChanges {
                target: play_button
                description: true
                locked: true
            }
        },
        State {
            name: 'make-and-playground'
            extend: 'horizontal'
            PropertyChanges {
                target: make_button
                description: true
            }
            PropertyChanges {
                target: play_button
                description: true
            }
        },
        State {
            name: 'full-unlocked'
            extend: 'vertical'
            PropertyChanges {
                target: make_button
                description: false
            }
            PropertyChanges {
                target: play_button
                description: false
            }
            PropertyChanges {
                target: bg_img_loader
                sourceComponent: bg_img
            }
        }
    ]

    KanoFonts.H2 {
        id: app_title

        text: app_data.title
        color: 'white'
        horizontalAlignment: Text.AlignHCenter

        anchors.margins: pane.margins
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        z: 1
    }

    KanoFonts.H3 {
        id: app_byline

        text: app_data.byline
        color: 'white'
        font.bold: false
        horizontalAlignment: Text.AlignHCenter

        anchors.margins: pane.margins
        anchors.top: app_title.bottom
        anchors.left: parent.left
        anchors.right: parent.right
        z: 1
    }

    KanoAppLauncher.MakeButton {
        id: make_button

        anchors.topMargin: 2 * pane.margins
        anchors.top: app_byline.bottom
        anchors.left: parent.left
        z: 1
    }

    KanoAppLauncher.PlayButton {
        id: play_button

        anchors.right: parent.right
        z: 1
    }

    Component {
        id: bg_img
        Components.BaseImage {
            source: app_data.image

            anchors.fill: parent
            fillMode: Image.PreserveAspectCrop
        }
    }

    Loader {
        id: bg_img_loader
        anchors.fill: parent
    }
}
