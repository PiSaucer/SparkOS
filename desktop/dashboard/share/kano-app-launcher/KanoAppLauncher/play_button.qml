import Kano.Colors 1.0

import KanoAppLauncher 1.0 as KanoAppLauncher


KanoAppLauncher.LaunchButton {
    button.text: qsTr('Playground')
    button.bg_color: KanoPalette.kano_orange
    button.border_color: KanoPalette.kano_orange_darker

    description_text: KanoAppLauncher.AppData.app_data.play_description
    onClicked: app.launch_play()
}
