pragma Singleton

import QtQuick 2.3
import KanoDashboard.Widgets.Templates 1.0 as Templates


Item {
    property QtObject open_view: Templates.OpenViewProcess {
    }
    property QtObject switch_mode: Templates.SwitchModeProcess {
    }
    property QtObject process: Templates.RawProcess {
    }
}
