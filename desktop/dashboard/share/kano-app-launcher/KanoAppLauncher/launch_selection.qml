import QtQuick 2.3

import KanoAppLauncher 1.0 as KanoAppLauncher
import Kano.Share 1.0 as KanoShare
import Kano.Fonts 1.0 as KanoFonts
import Kano.Components 1.0 as Components


Component {
    Item {
        property var app_data: KanoAppLauncher.AppData.app_data

        id: view
        property int button_h_merge: 2
        property int button_v_merge: 2
        property int rows: 2
        property int columns: 4

        property int tile_width: view.width / columns
        property int tile_height: view.height / rows

        property int margins: 20


        KanoAppLauncher.AppOptions {
            id: left_pane
            state: 'full-unlocked'

            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            width: parent.width / 4
            margins: view.margins
       }

        Rectangle {
            color: app_data.right_color

            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.right: parent.right
            anchors.left: left_pane.right

            Components.BaseImage {
                id: staff_picks_img
                source: 'staff_pick.png'

                padding: view.margins / 2
                overlay.color: staff_picks_label.color

                width: height
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.bottom: right_shares.top
            }

            KanoFonts.H2 {
                id: staff_picks_label

                text: qsTr('Staff Picks')
                color: Qt.lighter(parent.color, 1.8)
                font.bold: false

                anchors.margins: view.margins
                anchors.leftMargin: -view.margins / 2
                anchors.top: parent.top
                anchors.left: staff_picks_img.right
            }

            KanoShare.ShareGrid {
                id: right_shares

                rows: view.rows
                columns: view.columns

                anchors.margins: view.margins
                anchors.top: staff_picks_label.bottom
                anchors.bottom: parent.bottom
                anchors.left: parent.left
                anchors.right: parent.right

                share_list.app_name: app.app_name
                onShare_clicked: app.launch_share(share.scheme_url)
            }
        }
    }
}
