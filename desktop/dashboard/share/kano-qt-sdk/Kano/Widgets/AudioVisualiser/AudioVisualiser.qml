/**
 * AudioVisualiser.qml
 *
 * Copyright (C) 2017 Kano Computing Ltd.
 * License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
 *
 * A widget to visualise audio input.
 */


import QtQuick 2.3

import Kano.Fonts 1.0 as KanoFonts
import Kano.Peripherals 1.0


Item {
    id: root

    KanoFonts.H3 {
        id: message
        text: microphone.volume;
        horizontalAlignment: Text.AlignHCenter

        anchors.horizontalCenter: parent.horizontalCenter
    }

    Microphone {
        id: microphone
    }

    Component.onCompleted: {
        microphone.initialise();
        microphone.start();
    }

    // TODO: On RPi, the QAudioInput does not emit notify as you'd expect.
    //       Calling processAudio which seems to force it to start.
    Timer {
        id: clock
        interval: 1000  // ms
        running: true
        repeat: false
        onTriggered: {
            microphone.processAudio();
        }
    }
}
