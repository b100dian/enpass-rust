import QtQuick 2.0
import Sailfish.Silica 1.0

import "../delegates"

Page {
    id: page

    // The effective value will be restricted by ApplicationWindow.allowedOrientations
    allowedOrientations: Orientation.All

    SilicaListView {
        id: vaultListView
        model: vaults

        anchors.fill: parent

        // PullDownMenu and PushUpMenu must be declared in SilicaFlickable, SilicaListView or SilicaGridView
        PullDownMenu { }

        header: PageHeader {
            //: Vault overview page: header
            //% "Cameras"
            title: qsTrId("overview-header")
        }


		ViewPlaceholder {
			enabled: vaultListView.count == 0
			//: Vault overview page: no vaults
			//% "No vaults found."
			text: qsTrId("no-vaults")
			//: Vault overview page: no vaults hint
			//% "Select 'Send to Smartphone' on your camera to connect.  Use the trash can icon to view the WiFi password."
			hintText: qsTrId("no-vaults-hint")
		}

        delegate: VaultItem {
            vault: model
            width: ListView.view.width
            height: Theme.itemSizeSmall

			function openVaultPage() {
			pageStack.push("VaultPage.qml", {
					'vaultId': vault.identifier,
					'vaultName': vault.name,
					'directory': '',
					'directoryName': '',
				})
			}

			onClicked: {
				console.log("clicked on vault: " + vault.name)
				openVaultPage();
			}

			Component.onCompleted: {
				if (vaultListView.count == 1) {
				console.log("auto-opening vault page for single vault: " + vault.name)
					openVaultPage();
				}
			}
        }
    }
}
