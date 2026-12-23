import QtQuick 2.3

import Kano.Share 1.0
import Kano.Components 1.0 as Components


Components.Tile {
    signal selected(var share)
    property var share: Share {}

    id: tile

    image_source: share.cover
    onClicked: tile.selected(share)
}
