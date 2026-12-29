# NOTICE:
#
# Application name defined in TARGET has a corresponding QML filename.
# If name defined in TARGET is changed, the following needs to be done
# to match new name:
#   - corresponding QML filename must be changed
#   - desktop icon filename must be changed
#   - desktop filename must be changed
#   - icon definition filename in desktop file must be changed
#   - translation filenames have to be changed

# The name of your application
TARGET = harbour-enpass

CONFIG += sailfishapp_qml

DISTFILES += qml/harbour-enpass.qml \
    qml/cover/CoverPage.qml \
    qml/delegates/VaultItem.qml \
    qml/pages/ItemPage.qml \
    qml/pages/VaultOverviewPage.qml \
    qml/pages/VaultPage.qml \
    src/*.rs \
    Cargo.toml \
    Cargo.lock \
    harbour-enpass.desktop \
    harbour-enpass.profile

SAILFISHAPP_ICONS = 512x512

# to disable building translations every time, comment out the
# following CONFIG line
CONFIG += sailfishapp_i18n
