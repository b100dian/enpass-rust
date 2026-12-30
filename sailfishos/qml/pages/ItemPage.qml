import QtQuick 2.0
import Sailfish.Silica 1.0

Page {
    id: page

    property string itemTitle

    allowedOrientations: Orientation.All

    SilicaListView {
        anchors.fill: parent
        model: session.fields

        header: PageHeader {
            title: page.itemTitle
        }

        delegate: BackgroundItem {
            height: detail.height
            onClicked: {
                Clipboard.text = model.value
                Notices.show(qsTr("Copied %1").arg(model.key))
            }

            DetailItem {
                id: detail
                label: model.key
                value: model.value
            }
        }

        VerticalScrollDecorator { }
    }
}
