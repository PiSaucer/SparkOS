/**
 * scroll_handle.qml
 *
 * Copyright (C) 2017-2018 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * Styling for the handle of a scrollbar
 */


import QtQuick 2.3


Rectangle {
    anchors.centerIn: parent
    color: '#979797'
    implicitWidth: 20
    implicitHeight: 20
    radius: implicitWidth / 2
}
