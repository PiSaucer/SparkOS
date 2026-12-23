/**
 * slider_style.qml
 *
 * Copyright (C) 2017-2018 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * Styling for the scroll slider
 */


import QtQuick 2.3
import QtQuick.Controls.Styles 1.4

import KanoDashboard.Widgets.Styles 1.0 as Styles


SliderStyle {
    groove: Styles.ScrollGroove {}
    handle: Styles.ScrollHandle {}
}
