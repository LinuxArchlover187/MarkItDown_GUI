# MarkItDown GUI

An **unofficial**, third-party graphical interface (Tkinter) for converting
files to Markdown. It is a thin GUI wrapper around the Python package
[`markitdown`](https://github.com/microsoft/markitdown).

> **Disclaimer:** This project is **not affiliated with, endorsed by, or
> associated with Microsoft**. `markitdown` is Microsoft's open-source package;
> this repository only provides a separate desktop GUI that installs and uses
> that package. All trademarks belong to their respective owners.

## Features

- Pick files via a dialog and convert them to Markdown (up to 20 per run)
- Dark theme with a purple accent
- Installs `markitdown[all]` on demand, directly from the interface
- Checks for compatible updates of the `markitdown` package within the version range `>=0.1,<0.2`
  (the GUI itself is not updated by this check; update it via `git pull`)
- Restarts itself automatically after a `markitdown` update
- Packaged as a signed `MarkItDown.app` for macOS

## Usage

### macOS

No code editor is required — only Python.

1. Install **Python 3** from [python.org](https://www.python.org/downloads/macos/).
2. Double-click **`MarkItDown.app`**.
   - On the first launch macOS may block it ("unidentified developer", because the
     app is only ad-hoc signed). Then right-click the app → **Open** → **Open**, or
     allow it under System Settings → Privacy & Security → **Open Anyway**.
   - The app launches with a python.org Python 3.13 on Apple Silicon. If it does not
     open, use the script below instead.

Alternatively, run the script directly with any Python 3:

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

### Linux

Linux support is developed on the branch `feature/linux-port` and is not yet merged into `main`.
Check out that branch to use it (`git checkout feature/linux-port`).

1. Install Python 3 **with Tk support** (tkinter is a separate package on many distributions):
   - Debian/Ubuntu: `sudo apt install python3 python3-tk python3-venv python3-pip`
   - Fedora: `sudo dnf install python3 python3-tkinter`
   - Arch: `sudo pacman -S python tk`
2. Start the app with `python3 MarkItDown.py`.
3. Optional: add a start menu entry with `./linux_startmenue.sh`. Remove it later by
   deleting `~/.local/share/applications/markitdown-gui.desktop`.

On distributions that block `pip` in the system Python (PEP 668, e.g. recent
Debian/Ubuntu/Fedora), the app installs `markitdown` into its own environment at
`~/.local/share/markitdown-gui/venv` and restarts itself with that Python.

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

## License

This GUI is released under the [MIT License](LICENSE).

It depends on Microsoft's [`markitdown`](https://github.com/microsoft/markitdown)
package, which is licensed separately (also MIT) and is downloaded from PyPI at
runtime — it is **not** bundled in this repository.

Parts of this project were created with the help of AI tools.
