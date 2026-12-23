/**
 * base_button_style.qml
 *
 * Copyright (C) 2017-2018 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * Styling for the button upon which all other button styles are based
 */


import QtQuick 2.3
import QtQuick.Controls.Styles 1.4

import Kano.Fonts 1.0
import Kano.Colors 1.0


ButtonStyle {
    background: Rectangle {
        radius: control.radius
    }

    label: Component {
        Item {
            implicitHeight: label_text.height
            implicitWidth: label_text.width + icon_loader.width

            Component {
                id: icon
                Image {
                    source: control.icon
                }
            }

            Loader {
                id: icon_loader
                anchors.right: label_text.left
                anchors.top: parent.top
                anchors.bottom: parent.bottom
                width: height
                anchors.margins: 10
                sourceComponent: control.icon ? icon : null
            }

            H2 {
                id: label_text
                text: control.text
                color: control.font_color
                anchors.verticalCenter: parent.verticalCenter
                anchors.horizontalCenter: parent.horizontalCenter
                lineHeight: control.lineHeight
                verticalAlignment: Text.AlignVCenter
                horizontalAlignment: Text.AlignHCenter
            }
        }
    }
}
