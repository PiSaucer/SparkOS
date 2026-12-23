import KanoAppLauncher 1.0 as KanoAppLauncher


KanoAppLauncher.LaunchButton {
    button.text: qsTr('Make')
    description_text: KanoAppLauncher.AppData.app_data.make_description
    onClicked: app.launch_make()
}
