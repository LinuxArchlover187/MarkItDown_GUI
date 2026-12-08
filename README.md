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

> Linux support lives on the branch `feature/linux-port` and is not merged into `main` yet.
> The steps below use that branch.

This guide is written for beginners. You only need to type commands into a terminal
and copy them exactly. Commands are shown in code blocks.

#### Step 1: Open a terminal

- **Fedora / GNOME:** press the `Super` key (Windows key), type `Terminal`, press Enter.
- **Ubuntu / Debian / Mint:** press `Ctrl` + `Alt` + `T`.
- **KDE Plasma:** open the application menu and search for `Konsole`.

#### Step 2: Install Python with Tk support

The GUI needs Python 3 and the Tk toolkit (`tkinter`). Copy the line for your
distribution and paste it into the terminal. Your password will not be shown while
you type it; press Enter anyway.

| Distribution | Command |
|---|---|
| Fedora | `sudo dnf install python3 python3-tkinter python3-pip` |
| Debian / Ubuntu / Mint | `sudo apt install python3 python3-tk python3-venv python3-pip git` |
| Arch / Manjaro | `sudo pacman -S python tk python-pip git` |

Check that it worked:

```sh
python3 -c "import tkinter; print('Tk OK')"
```

You should see `Tk OK`. If you see an error, the Tk package is missing (see
[Troubleshooting](#troubleshooting-linux)).

#### Step 3: Download MarkItDown GUI

Choose **one** of the two options.

**Option A: with git (recommended, easy to update later)**

```sh
cd ~
git clone https://github.com/LinuxArchlover187/MarkItDown_GUI.git
cd MarkItDown_GUI
git checkout feature/linux-port
```

**Option B: without git (download a ZIP file)**

```sh
cd ~
curl -L -o MarkItDown_GUI.zip https://github.com/LinuxArchlover187/MarkItDown_GUI/archive/refs/heads/feature/linux-port.zip
unzip MarkItDown_GUI.zip
mv MarkItDown_GUI-feature-linux-port MarkItDown_GUI
cd MarkItDown_GUI
```

If `unzip` is missing, install it with `sudo dnf install unzip` (Fedora) or
`sudo apt install unzip` (Debian/Ubuntu). Use `curl` only if it is installed;
otherwise download the ZIP in your browser from the link above and extract it to
your home folder as `MarkItDown_GUI`.

#### Step 4: Start the app

Make sure you are inside the `MarkItDown_GUI` folder, then run:

```sh
python3 MarkItDown.py
```

The window **MarkItDown GUI** opens.

- If `markitdown` is not installed yet, the app asks whether it should install it.
  Click **Yes**. This needs an internet connection and can take a few minutes.
- On some systems (for example recent Fedora, Debian or Ubuntu versions) the system
  Python does not allow installing packages. In that case the app creates its own
  environment in `~/.local/share/markitdown-gui/venv`, installs `markitdown` there
  and restarts itself. This happens automatically. You do not need to do anything.

#### Step 5 (optional): Add a start menu entry

From inside the `MarkItDown_GUI` folder:

```sh
./linux_startmenue.sh
```

Now you can find **MarkItDown GUI** in the application menu. The entry points to the
folder where you ran the script. If you move the folder, run the script again.

To remove the entry, delete this file:

```sh
rm ~/.local/share/applications/markitdown-gui.desktop
```

#### Updating

- **With git:** open a terminal in the `MarkItDown_GUI` folder and run `git pull`.
- **With ZIP:** download the ZIP again and replace the folder.
- **The `markitdown` package:** click **Auf Updates prüfen** (Check for updates) in the
  app. When a new version is installed, the app restarts by itself.

The update check only covers the `markitdown` package. The GUI itself is updated with
`git pull` or a new ZIP download.

#### Troubleshooting (Linux)

| Problem | Solution |
|---|---|
| `tkinter` error or message "braucht tkinter" | Install the Tk package from Step 2 (`python3-tk` or `python3-tkinter`). |
| `ensurepip is not available` or venv error | Install `python3-venv` (Debian/Ubuntu): `sudo apt install python3-venv` |
| `No module named pip` | Install pip: `sudo dnf install python3-pip` (Fedora) or `sudo apt install python3-pip` (Debian/Ubuntu) |
| `command not found: python3` | Install Python 3 with the command from Step 2. |
| `./linux_startmenue.sh: Permission denied` | Run `chmod +x linux_startmenue.sh` once, then try again. |
| The window does not appear | Start from the terminal with `python3 MarkItDown.py` and read the error message. |

If none of this helps, open an issue on GitHub and include the text shown in the
terminal.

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
