import QtQuick 2.3

import Kano.Share 1.0
import Kano.Fonts 1.0 as KanoFonts
import Kano.Components 1.0 as Components


Components.BaseButton {
    signal selected(var share)

    property var share: Share {}
    property bool horizontal: true

    radius: 5

    states: [
        State {
            name: 'horizontal'
            when: card.horizontal
            PropertyChanges {
                target: share_label
                anchors.left: img.right
                anchors.top: card.top
            }
            PropertyChanges {
                target: img
                anchors.bottom: card.bottom
            }
        },
        State {
            name: 'vertical'
            when: !card.horizontal
            PropertyChanges {
                target: share_label
                anchors.top: img.bottom
                anchors.left: card.left
            }
            PropertyChanges {
                target: img
                anchors.right: card.right
            }
        }
    ]

    id: card
    onClicked: card.selected(share)

    height: 100
    width: 200

    Components.BaseImage {
        id: img
        padding: 0
        source: share.cover
        radius: parent.radius

        anchors.top: parent.top
        anchors.left: parent.left
    }

    ShareLabel {
        id: share_label
        share: card.share
        anchors.right: parent.right
        anchors.bottom: card.bottom
    }

    Loader {
        z: 10
        anchors.fill: parent
        sourceComponent: card.hovered ? hover_overlay : null
    }

    Component {
        id: hover_overlay
        Item {
            Rectangle {
                anchors.fill: parent

                color: 'black'
                opacity: 0.7
                radius: card.radius
            }

            KanoFonts.H3 {
                id: title
                text: card.share.title
                color: 'white'
                lineHeight: 1.2
                maximumLineCount: 1
                elide: Text.ElideLeft

                anchors.margins: 10
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.right: parent.right
            }
            KanoFonts.H4 {
                id: username
                text: card.share.description
                color: 'white'
                lineHeight: 1.2
                elide: Text.ElideRight

                anchors.margins: 10
                anchors.top: title.bottom
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.bottom: parent.bottom
            }
        }
    }
}
