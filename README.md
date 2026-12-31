# puddletag (Custom Fork)

A customized fork of [puddletag](https://github.com/Mohammad049-mm/puddletag/tree/main) featuring the built-in **MultiStream Tags** plugin,  custom application branding, and a streamlined startup without the splash screen and a new customized icon.

---
![Puddletag](screenshot.png)

## ✨ What's New in This Fork

- **MultiStream Tags Plugin (`puddlestuff/plugins/multisource`):** Adds online tag & cover sources directly to puddletag without external dependencies:
  - **Apple Music / iTunes:** Fetch high-resolution cover art and track metadata worldwide (supports custom cover dimensions).
  - **YouTube Music:** Search songs, artists, albums, and cover art without an API key.
  - **Deezer:** Retrieve song metadata, track numbers, and album covers.
  - **LRCLIB:** Automatically search and embed plain/synced lyrics and metadata.
  - **Spotify:** Import track and album metadata via Spotify URLs.
- **Custom Branding & Faster Startup:** Updated application icons and disabled the startup splash screen for quicker launching.

---

## 🚀 How to Activate MultiStream Tags (Multisource Plugin)

Both **YouTube Music** and **Spotify** require the `ytmusicapi` and `spotapi` Python libraries to work. Install them using one of the following methods:

### Option A: User Installation (Recommended for RPM / System-Wide Installs)
```bash
pip install --user ytmusicapi spotapi
```
*(Note: If your system blocks pip with an `externally-managed-environment` error, add `--break-system-packages`.)*

### Option B: Local Plugin `libs` Folder (When Running from Source)
Run this from the root `puddletag` directory:
```bash
pip install --target=puddlestuff/plugins/multisource/libs ytmusicapi spotapi
```

---

### Enable the Plugin in puddletag
1. Open **Edit → Preferences → Plugins** (or *Bearbeiten → Einstellungen → Plugins*).
2. Check the box next to **MultiStream Tags**.
3. Click **OK** and **restart puddletag**.
4. The new sources (**Apple Music / iTunes**, **YouTube Music**, **Deezer**, **Spotify**, and **LRCLIB**) will now be available under **Tag Sources** (and in *Preferences → Tag Sources* to configure cover sizes and options).




###  Run from Source (Fedora, Debian/Ubuntu, Arch, etc.)

1. **Install the required dependencies:**
   - **Fedora:**
     ```bash
     sudo dnf install python3-mutagen python3-pyparsing python3-pyqt6 python3-unidecode python3-send2trash python3-acoustid python3-pillow chromaprint-tools
     ```
   - **Debian / Ubuntu:**
     ```bash
     sudo apt install python3 python3-mutagen python3-pyparsing python3-pyqt6 python3-pyqt6.qtsvg qt6-svg-plugins python3-unidecode python3-send2trash python3-acoustid python3-pil libchromaprint-tools
     ```
   - **Arch Linux:**
     ```bash
     sudo pacman -S python-mutagen python-pyparsing python-pyqt6 qt6-svg python-unidecode python-send2trash python-pyacoustid python-pillow chromaprint
     ```

2. **Clone this repository and run puddletag:**
   ```bash
   git clone -b main https://github.com/Mohammad049-mm/puddletag.git
   cd puddletag
   python3 puddletag
   ```

---

## 📄 License

This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)** — see the [LICENSE](LICENSE) file for details. Upstream project: [puddletag/puddletag](https://github.com/puddletag/puddletag).
