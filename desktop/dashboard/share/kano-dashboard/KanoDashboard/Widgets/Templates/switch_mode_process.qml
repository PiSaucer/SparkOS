import Kano.Process 1.0

Process {
    id: switch_mode_proc
    function run(app) {
        app_state.play_open_sound();
        kano_profile.track_data(
            'kanoDashboard-appLaunch',
            '{ "appName": "' + app + '"}'
        );
        switch_mode_proc.start(
            "/usr/bin/touch", ["/tmp/dashtest-" + app]
        );
    }
    onFinished: {
        app_state.fade_out();
        Qt.quit();
    }
}
