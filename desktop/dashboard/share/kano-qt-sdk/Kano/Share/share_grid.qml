import QtQuick 2.3
import QtQml.Models 2.2

import Kano.Share 1.0
import Kano.Layouts 1.0


TileGridLayout {
    signal share_clicked(var share)
    property alias layout: visual_model.parts

    // TODO: Rename to ShareModel?
    property QShareList share_list: QShareList {
    }

    id: grid_view

    model: visual_model.parts.vertical_card
    spacing: 20

    Connections {
        target: delegate
        onSelected: grid_view.share_clicked(share)
    }

    DelegateModel {
        id: visual_model
        model: share_list.shares.slice(offset, tile_count + offset)
        delegate: Package {
            Item {
                Package.name: 'horizontal_card'
                ShareCard {
                    horizontal: true
                    share: modelData
                    onSelected: grid_view.share_clicked(share)
                    height: grid_view.content_height
                    width: grid_view.content_width
                    x: spacing / 2
                }
            }
            Item {
                Package.name: 'vertical_card'
                ShareCard {
                    horizontal: false
                    share: modelData
                    onSelected: grid_view.share_clicked(share)
                    height: grid_view.content_height
                    width: grid_view.content_width
                    x: spacing / 2
                }
            }
            Item {
                Package.name: 'tile'
                ShareTile {
                    share: modelData
                    onSelected: grid_view.share_clicked(share)
                    height: grid_view.content_height
                    width: grid_view.content_width
                    x: spacing / 2
                }
            }
        }
    }
}
