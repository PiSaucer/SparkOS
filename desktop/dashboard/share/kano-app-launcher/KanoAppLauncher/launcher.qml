/**
 * launcher.qml
 *
 * Copyright (C) 2016 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * Main mode launcher application
 */


import QtQuick 2.3
import QtQuick.Controls 1.4
import QtQuick.Layouts 1.2
import QtQuick.Window 2.2

import KanoAppLauncher 1.0 as KanoAppLauncher
import Kano.Share 1.0
import Kano.Process 1.0
import Kano.Components 1.0 as Components


ApplicationWindow {
    id: main_window
    flags: Qt.FramelessWindowHint
    visible: true
    color: 'transparent'

    width: loader.width
    height: loader.height

    x: (Screen.width - width) / 2
    y: (Screen.height - height) / 2

    property bool locked: false

    Component.onCompleted: app.app_launched.connect(Qt.quit)

    Process {
        id: mouse_sync
    }

    // Sync the X11 mouse with QT5 - it is not perfect
    MouseArea {
          anchors.fill: parent
	  hoverEnabled: true
          onPositionChanged: {
	     mouse_sync.start("xdotool mousemove " + mouse.x + " " + mouse.y);
          }
    }

    Process {
        id: level_proc
        Component.onCompleted: level_proc.get_level()
        function get_level() {
            level_proc.start(
                'kano-profile-query ' +
                KanoAppLauncher.AppData.app_name +
                ' ' +
                KanoAppLauncher.AppData.app_data.progress_key
            );
        }
        onReadyRead: {
            var level = parseInt(readAll()),
                state = 'make-only',
                app_name = KanoAppLauncher.AppData.app_name;

            if (app_name == 'make-minecraft') {
                state = 'make-and-playground';
            } else if (isNaN(level) || level < 3) {
                state = 'make-only';
            } else if (level < 5) {
                state = 'make-and-playground';
            } else {
                state = 'full-unlocked';
            }

            loader.state = state

        }
    }

    KanoAppLauncher.LaunchSelection {
        id: launch_selection
    }

    Component {
        id: restricted_launch_selection
        KanoAppLauncher.RestrictedLaunchSelection {
            locked: main_window.locked
        }
    }

    Loader {
        id: loader
        anchors.centerIn: parent
        clip: true

        Components.KanoButton {
            id: close_button
            text: '╳'
            font_color: Qt.darker(bg_color, 1.8)
            border_width: 0
            lineHeight: 1
            z: 1

            anchors.margins: 15
            anchors.right: parent.right
            anchors.top: parent.top

            onClicked: Qt.quit()
        }

        states: [
            State {
                name: 'restricted'
                PropertyChanges {
                    target: loader
                    width: 500
                    height: 260
                    sourceComponent: restricted_launch_selection
                }
                PropertyChanges {
                    target: close_button
                    bg_color: KanoAppLauncher.AppData.app_data.left_color
                }
            },
            State {
                name: 'make-only'
                extend: 'restricted'
                PropertyChanges {
                    target: main_window
                    locked: true
                }
            },
            State {
                name: 'make-and-playground'
                extend: 'restricted'
                PropertyChanges {
                    target: main_window
                    locked: false
                }
            },
            State {
                name: 'full-unlocked'
                PropertyChanges {
                    target: loader
                    width: 1000
                    height: 550
                    sourceComponent: launch_selection
                }
                PropertyChanges {
                    target: close_button
                    bg_color: KanoAppLauncher.AppData.app_data.right_color
                }
            }
        ]
        state: 'make-only'
    }
}
