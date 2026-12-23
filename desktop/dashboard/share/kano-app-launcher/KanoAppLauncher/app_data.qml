pragma Singleton

import QtQuick 2.0

QtObject {
    property var apps: {
        'make-pong': {
            title: qsTr('Make Pong'),
            byline: qsTr('Don’t just play pong, make your own version for others to play'),
            make_description: qsTr('Challenges where you learn to change the ball, paddle and rules of Pong'),
            play_description: qsTr('Use code to play, break and hack your own crazy versions of Pong'),
            image: 'app_icons/make-pong.png',
            progress_key: 'level',

            left_color: '#34495e',
            right_color: '#1a2f4b'
        },
        'kano-draw': {
            title: qsTr('Make Art'),
            byline: qsTr('Create your own masterpieces with the power of code'),
            make_description: qsTr('Challenges that teach you to code and control shapes to make art'),
            play_description: qsTr('Start with a blank canvas and let your creativity go wild'),
            image: 'app_icons/make-art.png',
            progress_key: 'groups.basic.challengeNo',

            left_color: '#3a525d',
            right_color: '#2f454f'
        },
        'make-minecraft': {
            title: qsTr('Hack Minecraft'),
            byline: qsTr('Code your own super powers and unleash them on the world'),
            make_description: qsTr('Step-by-step challenges that teach you to control the world of Minecraft'),
            play_description: qsTr('Freedom to invent your own Minecraft powers and use them to create chaos'),
            image: 'app_icons/make-minecraft.png',
            progress_key: 'level',

            left_color: '#739e5c',
            right_color: '#4e6e3e'
        },
        'default': {
            title: qsTr('Some App'),
            byline: qsTr('Code some stuff to see changes in the app.'),
            make_description: qsTr(''),
            play_description: qsTr(''),
            image: 'app_icons/default.png',
            progress_key: 'level',

            left_color: '#739e5c',
            right_color: '#4e6e3e'
        }
    }
    property string app_name: app.app_name
    property var app_data: app.app_name in apps ? apps[app.app_name] : apps['default']
}
