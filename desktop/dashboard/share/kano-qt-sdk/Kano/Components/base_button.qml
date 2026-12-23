/**
 * base_button.qml
 *
 * Copyright (C) 2017-2018 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * A standard button with the base styling template
 */


import QtQuick 2.3
import QtQuick.Controls 1.4

import Kano.Styles 1.0 as Styles


Button {
    property alias cursorShape: mouse_area.cursorShape

    property color font_color: 'white'
    property color border_color: 'black'
    property color disabled_color: '#9e9e9e'
    property int border_width: button.hovered ? 3 : 1
    property int radius: 5
    property int lineHeight: 2
    property bool disabled: false
    property url icon: disabled ? 'lock.png' : ''

    id: button

    anchors.margins: 10

    MouseArea {
        id: mouse_area
        anchors.fill: parent
        onPressed:  mouse.accepted = button.disabled
        cursorShape: button.disabled ? Qt.ForbiddenCursor : Qt.PointingHandCursor
    }

    style: Styles.BaseButtonStyle {
    }
}
