import QtQuick 2.3

import Kano.Components 1.0 as Components
import Kano.Fonts 1.0 as Fonts


Item {
    id: wrapper
    signal clicked
    property alias button: button
    property string description_text: qsTr('Lorem ipsum')
    property string locked_text: qsTr('Unlocks at challenge 3')
    property bool description: false
    property bool locked: false

    property int margins: button.anchors.margins

    anchors.margins: margins

    states: [
        State {
            name: 'button-only'
            when: !wrapper.description
            PropertyChanges {
                target: desc_loader
                sourceComponent: undefined
            }
            PropertyChanges {
                target: bg_loader
                sourceComponent: undefined
            }
            PropertyChanges {
                target: wrapper
                implicitHeight: button.height
            }
            PropertyChanges {
                target: locked_loader
                sourceComponent: undefined
                height: 0
            }
        },
        State {
            name: 'description'
            when: wrapper.description && !wrapper.locked
            PropertyChanges {
                target: desc_loader
                sourceComponent: desc_wrapper
            }
            PropertyChanges {
                target: bg_loader
                sourceComponent: bg_wrapper
            }
            PropertyChanges {
                target: wrapper
                implicitHeight: button.height + desc_loader.height + 4 * wrapper.margins
            }
            PropertyChanges {
                target: locked_loader
                sourceComponent: undefined
                height: 0
            }
        },
        State {
            name: 'locked-description'
            extend: 'description'
            when: wrapper.description && wrapper.locked
            PropertyChanges {
                target: wrapper
                implicitHeight: button.height + desc_loader.height + locked_loader.height + 4 * wrapper.margins
            }
            PropertyChanges {
                target: locked_loader
                sourceComponent: locked_wrapper
                height: locked_wrapper.height
            }
            PropertyChanges {
                target: button
                disabled: true
            }
        }
    ]

    Component {
        id: bg_wrapper

        Rectangle {
            anchors.fill: parent
            color: '#000000'
            opacity: 0.4
            radius: 5
        }
    }

    Component {
        id: desc_wrapper

        Fonts.H3 {
            id: desc
            text: wrapper.description_text
            color: 'white'
            font.bold: false
            horizontalAlignment: Text.AlignHCenter
        }
    }

    Component {
        id: locked_wrapper

        Fonts.H5 {
            id: locked_txt
            text: wrapper.locked_text
            color: 'white'
            font.bold: false
            horizontalAlignment: Text.AlignHCenter
        }
    }

    Loader {
        id: bg_loader
        anchors.fill: parent
    }

    Loader {
        id: desc_loader
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.margins: wrapper.margins
    }

    Components.KanoButton {
        id: button
        onClicked: wrapper.clicked()
        anchors.bottom: locked_loader.top
        anchors.left: parent.left
        anchors.right: parent.right
    }

    Loader {
        id: locked_loader
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: wrapper.margins
    }
}
