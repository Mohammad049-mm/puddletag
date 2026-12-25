# puddletag

A customized fork of [puddletag](https://github.com/Mohammad049-mm/puddletag) featuring the built-in **MultiStream Tags** plugin, **AcoustID** audio fingerprinting support, custom application branding, and a streamlined startup without the splash screen.

## Installation (Fedora RPM)

1. Download the latest **`.rpm`** package directly from the [Releases page](https://github.com/Mohammad049-mm/puddletag/releases).
2. Install or upgrade the package using `dnf` (all required system dependencies such as Qt6 and `chromaprint-tools` are resolved automatically):
   ```bash
   sudo dnf install ./puddletag-*.x86_64.rpm
   ```

## What's New in This Fork

- **MultiStream Tags Plugin (`puddlestuff/plugins/multisource`):** Adds four keyless online tag sources directly to puddletag:
  - **YouTube Music:** Search songs, artists, albums, and cover art without an API key.
  - **iTunes / Apple Music:** Fetch high-resolution cover art and track metadata worldwide.
  - **Deezer:** Retrieve song metadata, track numbers, and album covers.
  - **LRCLIB:** Automatically search and embed plain/synced lyrics and metadata.
- **AcoustID Fingerprinting:** Built-in support for audio fingerprinting via `chromaprint-tools` (`fpcalc`).
- **Custom Branding & UI:** Updated application icons and disabled startup splash screen for faster launching.

## Run from Source (Linux / Fedora)

<<<<<<< HEAD
1. Install the required Fedora dependencies:
   ```bash
   sudo dnf install python3-mutagen python3-pyparsing python3-pyqt6 python3-unidecode python3-send2trash python3-acoustid python3-pillow python3-requests chromaprint-tools
   ```
2. Run directly from the repository root:
   ```bash
   python3 puddletag
   ```

