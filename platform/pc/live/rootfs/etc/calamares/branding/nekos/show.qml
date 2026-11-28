/* Shown while the system is being copied to the disk. */
import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    Slide {
        Image {
            id: picture
            source: "welcome.png"
            width: 480; height: 270
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: picture.horizontalCenter
            anchors.top: picture.bottom
            anchors.topMargin: 12
            text: qsTr("Nekos Pi OS is being installed.<br/>" +
                  "This takes a few minutes. The PC asks to restart when it is done.")
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }
}
