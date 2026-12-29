import QtQuick 2.0
import Sailfish.Silica 1.0

Page {
    id: page

    property string vaultId
    property string vaultName
    property bool unlocked

    allowedOrientations: Orientation.All

    SilicaListView {
        anchors.fill: parent
        model: page.unlocked ? session.items : null

        header: Column {
            width: parent.width

            PageHeader {
                title: page.vaultName
            }

            PasswordField {
                id: passwordField

                visible: !page.unlocked
                EnterKey.enabled: text.length > 0
                EnterKey.onClicked: {
                    page.unlocked = session.unlock(page.vaultId, text)
                    errorLabel.visible = !page.unlocked
                    text = ""
                }
            }

            Label {
                id: errorLabel

                visible: false
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                color: Theme.errorColor
                text: qsTr("Could not unlock the vault. Wrong password?")
            }
        }

        delegate: BackgroundItem {
            onClicked: {
                if (session.open_item(model.item_id)) {
                    pageStack.push(Qt.resolvedUrl("ItemPage.qml"), { 'itemTitle': model.title })
                }
            }

            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                anchors.verticalCenter: parent.verticalCenter
                truncationMode: TruncationMode.Fade
                text: model.title
            }
        }

        VerticalScrollDecorator { }
    }
}
