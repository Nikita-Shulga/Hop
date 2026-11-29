# Changelog

## 2.2.1

- **Clicks work over the internet:** pressing a mouse button over an internet connection was mistaken for a file download request, so the press never reached the computer — clicks, drags and selections did nothing (only Wi-Fi worked). Mouse presses now go through, and file downloads keep working with every viewer version.
- **The screen wakes up when you connect:** if the computer's display had turned itself off, it stayed off when a viewer connected, so the picture looked frozen. Hop now turns the display back on as soon as someone signs in, on Wi-Fi or over the internet. On Windows, moving the pointer from a viewer also counts as using the computer, so the display no longer turns off while you work remotely.
- **Hop tells you when your server has no relay:** without one, devices on other networks (mobile data, hotels, a home connection behind the provider's shared address) usually can't connect, and nothing said why. The Internet access card now warns when your connection server offers no relay, with **How to add it**. The server guide now adds the relay in the Cloudflare dashboard, with no command line.
- **Mac: the connection server and updates work on every Mac:** the Mac app now carries its own trusted root certificates. Before, its HTTPS connections relied on certificate files left over from the build machine, so on Macs without them (no Homebrew, for example) internet access and updates could fail certificate checks.

## 2.2.0

- **One-click Connect over the internet:** computers you've connected to from Hop's connection window now stay under **Your devices** in the Hop window with a **Connect** button. If the window remembers the password (the default), one click opens the computer and signs in. Remove one with **×**. Computers you connected to before this update appear the next time the connection window opens.

## 2.1.2

- **Русский язык:** Hop can now be used in Russian. Pick **English** or **Русский** under **Settings → Appearance → Language** in the Hop window (it also covers notifications, update and error messages, and the viewer windows Hop opens) or in a viewer's Settings on any device. English stays the default; the choice applies instantly and is remembered.

## 2.0.2

- Windows keyboard shortcuts now use native virtual keys, so Ctrl+A/C/V and other shortcuts work when the host keyboard layout is not English. Ordinary Unicode typing is preserved.
- Windows updates now replace the executable and runtime together and restore the previous version if replacement fails. Unrelated files are preserved, incomplete downloads are rejected, and recovery files are retained if rollback fails.
- Changing **Allow control** updates already-connected viewers immediately, including when control is turned back on.
- Internet file transfers reject incomplete or oversized payloads, and transfers stop when control is revoked. Additional Windows reserved filenames are handled safely on both platforms.
- Desktop notifications are now implemented on Windows as well as macOS.
- Added cross-platform HTTP, WebSocket, WebRTC, file-transfer and updater regression tests. Release builds check viewer parity and Windows screen capture.
- Windows CI uses the configured Python interpreter consistently.

## 2.0.1

- Direct **Download** buttons for Windows and Mac on the GitHub page.
- A clearer "How it works" picture.
- More reliable automatic builds: every release is started, signed in to and updated once on Windows and Mac before it's published.

## 2.0.0 — Hop

- **New name and icon:** Local View is now **Hop**. Settings, pairings and the shared folder carry over automatically.
- **One-click updates:** Hop checks GitHub and updates itself (Settings → About, or the banner when a new version is out).
- **Nearby devices:** other Apple devices on your Wi-Fi are listed separately and can be hidden.
- **Stable Mac signature:** updates keep their Screen Recording and Accessibility permissions.
- New GitHub page, guide and screenshots.

## 1.5.0 — first public release (as Local View)

- See and control your Mac or PC from any browser, on Wi-Fi or over the internet (WebRTC, end to end encrypted).
- Private connection server on Cloudflare; device pairing with a code; strong passwords; lockouts.
- Second screen, clipboard, files, gestures, iPhone Home Screen app, Windows and Mac apps.
