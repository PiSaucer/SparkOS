import QtQuick 2.3

import Kano.Fonts 1.0 as KanoFonts
import Kano.Components 1.0 as Components
import KanoAppLauncher 1.0 as KanoAppLauncher


AppOptions {
    id: options
    property bool locked: true

    state: locked ? 'make-only' : 'make-and-playground'
}
