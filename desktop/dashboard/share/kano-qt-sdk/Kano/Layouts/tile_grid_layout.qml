import QtQuick 2.3


GridView {
    signal tile_clicked(var tile)

    property int rows: 4
    property int columns: 4
    property int offset: 0
    property int spacing: 0
    property var tile_model: []

    readonly property int tile_count: rows * columns

    id: grid_view

    cellHeight: Math.floor(height / rows)
    cellWidth: Math.floor(width / columns)

    anchors.leftMargin: anchors.margins - spacing / 2
    anchors.rightMargin: anchors.margins - spacing / 2
    anchors.bottomMargin: anchors.margins - spacing

    property real content_width: cellWidth - spacing
    property real content_height: cellHeight - spacing

    model: tile_model.slice(offset, tile_count + offset)
}
