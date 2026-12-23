import QtQuick 2.3

import Kano.Share 1.0


ListView {
    signal share_clicked(var share)
    property alias app_name: share_list.app_name
    property alias share_count: share_list.share_count

    id: list_view

    QShareList { // TODO: Rename to ShareModel ?
        id: share_list
    }

    spacing: 10
    model: share_list.shares
    delegate: ShareCard {
        share: modelData
        onClicked: list_view.share_clicked(share)
        width: list_view.width
    }
}
