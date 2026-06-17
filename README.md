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

### macOS

Double-click the bundled `MarkItDown.app`, or run the script directly:

```sh
python3 MarkItDown.py
```

### Windows

No code editor is required — only Python.

1. Install **Python 3** from [python.org](https://www.python.org/downloads/windows/)
   (enable "Add python.exe to PATH" during setup).
2. Double-click **`MarkItDown.pyw`**. The `.pyw` extension launches the GUI with
   `pythonw`, so it starts without a console window.

Alternatively, run `python MarkItDown.py` from a terminal.

## Development

After changing `MarkItDown.py`, rebuild and re-sign the app:

```sh
./app_aktualisieren.sh
```

The script copies `MarkItDown.py` to `MarkItDown.app/Contents/Resources/Gui.py`
and re-signs the app.

## Requirements

- macOS or Windows with Python 3
- `markitdown[all]` (can be installed from within the interface)
- Optional: `ffmpeg` for audio transcription
