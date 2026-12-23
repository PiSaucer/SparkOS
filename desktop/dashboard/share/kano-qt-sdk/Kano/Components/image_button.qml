/**
 * image_button.qml
 *
 * Copyright (C) 2017-2018 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * An image which also functions as a button
 */


import QtQuick 2.3
import QtQuick.Controls 1.4

import Kano.Components 1.0 as Components
import Kano.Styles 1.0 as Styles
import Kano.Colors 1.0


Components.BaseButton {
    property string image_source: ''
    property color hover_color: 'white'
    property real hover_opacity: 0.1

    id: button

    style: Styles.ImageButtonStyle {
    }
}
