# puddletag

A customized fork of [puddletag](https://github.com/puddletag/puddletag) featuring the built-in **MultiStream Tags** plugin, custom application branding, and a streamlined startup without the splash screen.

## Installation (Fedora RPM)

Download the latest **`.rpm`** package directly from the [Releases page](https://github.com/Mohammad049-mm/puddletag/releases/tag/3.0.0) and install it with:

```bash
sudo dnf install ./puddletag-*.x86_64.rpm
```

## What's New in This Fork
- **MultiStream Tags Plugin (`puddlestuff/plugins/multisource`):** Adds four keyless online tag sources directly to puddletag:
  - **YouTube Music:** Search songs, artists, albums, and cover art without an API key.
  - **iTunes / Apple Music:** Fetch high-resolution cover art and track metadata worldwide.
  - **Deezer:** Retrieve song metadata, track numbers, and album covers.
  - **LRCLIB:** Automatically search and embed plain/synced lyrics and metadata.
- **Custom Branding & UI:** Updated application icons and disabled startup splash screen for faster launching.

## Run from Source (Linux / Fedora)
1. Install dependencies:
   ```bash
   sudo dnf install python3-mutagen python3-configobj python3-pyparsing python3-pyqt6 python3-unidecode python3-send2trash python3-lxml python3-pillow python3-requests
   ```
2. Run from source:
   ```bash
   python3 puddletag
   ```
