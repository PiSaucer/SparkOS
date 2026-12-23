/**
 * kano_button_style.qml
 *
 * Copyright (C) 2017-2018 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * Styling for standard Kano buttons
 */


import QtQuick 2.3
import QtQuick.Controls.Styles 1.4

import Kano.Fonts 1.0
import Kano.Colors 1.0
import Kano.Styles 1.0 as Styles


Styles.BaseButtonStyle {
    background: Rectangle {
        color: control.disabled ? control.disabled_color :
            control.hovered ? Qt.lighter(control.bg_color, 1.1): control.bg_color
        radius: control.radius
        border.width: control.border_width
        border.color: control.disabled ?
            control.disabled_color :
            control.border_color
    }
}
