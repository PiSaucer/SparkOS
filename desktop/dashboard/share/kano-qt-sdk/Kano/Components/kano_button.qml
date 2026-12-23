/**
 * base_button.qml
 *
 * Copyright (C) 2017-2018 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * A standard "Kano-style" button
 */


import QtQuick 2.3
import QtQuick.Controls 1.4

import Kano.Components 1.0 as Components
import Kano.Styles 1.0 as Styles
import Kano.Colors 1.0


Components.BaseButton {
    property color bg_color: KanoPalette.kano_green
    border_color: KanoPalette.kano_green_darker

    id: button

    style: Styles.KanoButtonStyle {
    }
}
