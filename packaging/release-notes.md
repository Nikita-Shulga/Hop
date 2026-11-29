Remote control over the internet now works properly:

- **Clicks work over the internet.** A mouse press sent over an internet connection was mistaken for a file download request, so it never reached the computer: clicks, drags and text selection did nothing, while Wi-Fi worked. Presses now go through; file downloads keep working.
- **The screen wakes up when you connect.** If the computer's display had turned itself off, it stayed off when you connected, so the picture looked frozen. Hop now turns the display on as soon as someone signs in (Wi-Fi or internet). On Windows, moving the pointer from a viewer also counts as using the computer, so the display no longer turns off while you work remotely.
- **Hop tells you when your server has no relay.** Without one, devices on other networks (mobile data, hotels, a home connection behind the provider's shared address) usually can't connect. The Internet access card now warns about it, with **How to add it**; the server guide adds the relay in the Cloudflare dashboard, with no command line.
- **Mac: internet access and updates work on every Mac.** The Mac app now carries its own trusted root certificates instead of relying on certificate files from the build machine.

Update Hop on every computer: the click and screen fixes are in the computer you connect **to**, the certificate fix in the Mac app.

Windows and macOS use the same host, viewer and protocol code. Windows still requires a virtual display driver or HDMI dummy plug to create an additional host display; Mac hosts can create a virtual display directly. See the [validation checklist](https://github.com/Nikita-Shulga/Hop/blob/main/docs/VALIDATION.md) for automated coverage and checks that require physical devices or separate networks.
