# Use AshaSathi on an Android phone

The APK opens the same Flutter notebook served by the computer. The computer hosts FastAPI, MongoDB and the optional Sarvam credential. Keep it awake on the same trusted Wi-Fi as the phone. Android 8 or later and an up-to-date Android System WebView or Chrome are required.

1. On the computer, start Docker Desktop. Run `docker compose up -d` from the project and open [the local notebook](http://localhost:3000/home).
2. In PowerShell run `(Get-NetIPAddress -InterfaceAlias 'Wi-Fi' -AddressFamily IPv4).IPAddress`. On the phone, open `http://COMPUTER-IP:3000/api/v1/health` in Chrome. A successful response contains AshaSathi. Use the computer's Wi-Fi address, not the phone's address.
3. On the phone, [download the signed APK](https://raw.githubusercontent.com/callmesidhu/AI-WisprFlow-hackathon/main/output/android/AshaSathi.apk), open Downloads and tap AshaSathi.apk. If Android prompts, allow installation from that source for this install. You can disable the permission afterward.
4. Launch AshaSathi, enter the computer's Wi-Fi IPv4 address and tap **Open notebook**. The phone gets its own fictional notebook. Keep Docker running while using the phone.
5. The microphone detects English, Malayalam, or Hindi on each turn, and replies follow the detected language. Settings lets you choose fixed languages. Tap **Talk to AshaSathi**, tap **Record a turn**, grant microphone access while using the app, speak, and pause. The turn sends automatically and listening resumes after the reply. Tap **Pause conversation** when finished. Review the exact proposed report and time before approving.
6. For external dictation, focus **Quick report** and use the installed Wispr Flow dictation control or keyboard. You can also paste the transcript. For the six-turn demonstration, follow [the recording script](DEMO_SCRIPT.md).

## Connection troubleshooting

If Chrome on the phone cannot open the health URL, verify both devices are on the same Wi-Fi and the PC's address has not changed. Guest Wi-Fi may isolate devices. If Windows Firewall blocks the connection, run this once in **Administrator PowerShell** on your trusted network:

```powershell
New-NetFirewallRule -DisplayName 'AshaSathi WiFi demo' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 3000 -InterfaceAlias 'Wi-Fi' -RemoteAddress LocalSubnet
```

Remove that exception after the demo with `Remove-NetFirewallRule -DisplayName 'AshaSathi WiFi demo'`. The LAN hop is plain HTTP. Use fictional data only. The APK forwards traffic through a device-local loopback origin so Android WebView can request microphone access. A normal phone browser on the PC's plain HTTP LAN address may block its microphone.

## Build the APK again

Install JDK 17 or newer, Android SDK Platform 36 and build-tools 36.0.0. Set ANDROID_HOME and JAVA_HOME, then run `python scripts/build_android.py`. The output is `output/android/AshaSathi.apk`. The SDK signs it with the developer's local debug certificate for sideload testing. Signing keys stay outside the repository. A build from a different developer's certificate requires removing the old installation before installing that build.

Version 1.1 includes the native launcher icon and startup screen. Install it over version 1.0 from the same signing key to keep the existing setup. To regenerate the Android and web icons from the supplied monogram after editing the artwork, install Pillow and run `python scripts/build_brand_assets.py`.
