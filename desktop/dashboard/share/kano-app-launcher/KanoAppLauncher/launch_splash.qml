import QtQuick 2.3

import Kano.Share 1.0


Component {
    Item {
        property int splash_length: 3000
        property int spacing: 10
        anchors.fill: parent

        Timer {
            interval: splash_length
            running: true
            repeat: false
            onTriggered: Qt.quit()
        }

        Item {
            height: splash_img.height + splash_text.height + spacing
            anchors.centerIn: parent
            Image {
                id: splash_img
                anchors.horizontalCenter: parent.horizontalCenter
                source: './splash.png'
                width: 400
                height: width
            }

            Text {
                id: splash_text
                anchors.top: splash_img.bottom
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.margins: spacing
                color: 'white'
                text: qsTr('Loading...')
                font.pixelSize: 50
            }
        }
    }
}
