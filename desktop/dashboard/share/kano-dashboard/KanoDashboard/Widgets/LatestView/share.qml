/**
 * share.qml
 *
 * Copyright (C) 2016 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * Represents a single share
 */


import QtQuick 2.3
import QShare 1.0

import KanoDashboard.Widgets.Templates 1.0 as Templates


Templates.ImageWidget {
    signal launch_share(var mouse, string share_id)
    property QShare share

    activatable: true
    height: width
    source: share.cover
    // FIXME: Sending a signal to launch instead of launching directly as this
    //        share might be replaced before returning, causing the process to
    //        be deleted and hence the fade in does not happen.
    onClicked: launch_share(mouse, share.id)
    fillMode: Image.PreserveAspectCrop
    radius: 5

    Rectangle {
        anchors.fill: parent
        z: -1
        radius: parent.radius
        anchors.margins: parent.padding + 1
    }
}
