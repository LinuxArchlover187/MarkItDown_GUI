# MarkItDown GUI

A simple interface (Tkinter) for converting files to Markdown using the
Python package [`markitdown`](https://github.com/microsoft/markitdown).

## Features

- Pick files via a dialog and convert them to Markdown (up to 20 per run)
- Dark theme with a purple accent
- Installs `markitdown[all]` on demand, directly from the interface
- Checks for compatible updates within the version range `>=0.1,<0.2`
- Packaged as a signed `MarkItDown.app` for macOS

## Usage

Run directly as a script:

```sh
python3 MarkItDown.py
```

Or double-click the bundled `MarkItDown.app`.

## Development

After changing `MarkItDown.py`, rebuild and re-sign the app:

```sh
./app_aktualisieren.sh
```

The script copies `MarkItDown.py` to `MarkItDown.app/Contents/Resources/Gui.py`
and re-signs the app.

## Requirements

- macOS with Python 3
- `markitdown[all]` (can be installed from within the interface)
