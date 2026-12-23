/**
 * image_button_style.qml
 *
 * Copyright (C) 2017-2018 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * Styling for the ImageButton widget
 */


import QtQuick 2.7

import Kano.Styles 1.0 as Styles


Styles.BaseButtonStyle {
    background: AnimatedImage {
        source: control.image_source

        Rectangle {
            anchors.fill: parent
            opacity: control.hovered ? hover_opacity : 0
            color: control.hover_color
            radius: control.radius
            border.width: control.border_width
            border.color: control.border_color
        }
    }

}
