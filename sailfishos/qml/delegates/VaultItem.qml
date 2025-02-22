import QtQuick 2.0
import Sailfish.Silica 1.0

ListItem {
    id: root
    anchors { leftMargin: Theme.horizontalPageMargin }

    property var vault

    Row {
        spacing: Theme.paddingLarge

        IconButton {
            icon.source: "image://theme/icon-m-secure?" + (pressed
                         ? Theme.highlightColor
                         : Theme.primaryColor)
        }

        Column {
            Label {
                id: nameLabel

                verticalAlignment: descriptionLabel.visible? Text.AlignTop : Text.AlignVCenter
                // fontSizeMode: Text.HorizontalFit
                height: descriptionLabel.visible ? (root.height * 2 / 3) : root.height
                width: root.width

                maximumLineCount: descriptionLabel.visible ? 1 : 2
                wrapMode: Text.Wrap

                text: vault.name
            }

            Label {
                id: descriptionLabel

                font.pixelSize: Theme.fontSizeSmall
                verticalAlignment: Text.AlignBottom
                height: root.height / 3
                width: root.width

                color: Theme.secondaryHighlightColor

                maximumLineCount: 1
                wrapMode: Text.Wrap

                visible: vault.description !== null

                text: {
                    if (vault.description !== null ) {
                        return vault.description;
                    } else {
                        return "";
                    }
                }
            }
        }
    }
}
