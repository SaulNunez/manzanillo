import QtQuick
import QtQuick.Window
import QtQuick.Controls

// A ToolBar with a flat fill instead of Fusion's default shaded/bordered toolbar
// panel, so it reads as part of the window chrome rather than a separate gray bar.
// Where the desktop publishes a "header" colour (KDE colour schemes, via
// headerColors - see header_colors.py) it uses that, the same colour as the
// titlebar above it, and falls back to the window colour while the window is
// inactive (as the titlebar dims) or where there's no header colour at all.
// A hairline along the bottom separates it from the page content.
ToolBar {
    id: flatToolBar

    readonly property bool headerFill: headerColors.available && flatToolBar.Window.active
    readonly property color fillColor: flatToolBar.headerFill ? headerColors.background : Colors.systemPalette.window

    // Text and ToolButton labels follow the header's foreground on the header fill.
    palette.windowText: flatToolBar.headerFill ? headerColors.foreground : Colors.systemPalette.windowText
    palette.buttonText: flatToolBar.headerFill ? headerColors.foreground : Colors.systemPalette.buttonText

    // Every header bar is as tall as one holding an icon+text ToolButton, whatever it
    // actually contains, so the page toolbars (with or without actions) and the empty
    // strip above the sidebar all line up.
    readonly property ToolButton heightReference: ToolButton {
        text: "Xg"
        font: flatToolBar.font  // not in the scene, so it would not inherit it
        icon.name: "view-refresh"
    }
    implicitHeight: Math.max(implicitContentHeight, heightReference.implicitHeight) + topPadding + bottomPadding

    leftPadding: 8
    rightPadding: 8
    topPadding: 4
    bottomPadding: 4

    background: Rectangle {
        objectName: "flatToolBarFill"
        color: flatToolBar.fillColor

        Rectangle {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            height: 1
            color: flatToolBar.palette.mid
        }
    }
}
