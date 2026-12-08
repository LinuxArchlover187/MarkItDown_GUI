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
- Dark theme with a purple accent (default); five color schemes and a custom accent
  color in the settings menu (see [Settings](#settings))
- Checks for new versions of Python and of the app itself, and updates the app with one
  click (see [Updating](#updating))
- Progress bar during conversion, installation and update checks
- Installs `markitdown[all]` on demand, directly from the interface
- Checks for compatible updates of the `markitdown` package within the version range `>=0.1,<0.2`
- Restarts itself automatically after a `markitdown` or app update
- Interface in German or English, depending on the system language
- Packaged as a signed `MarkItDown.app` for macOS

## Usage

This section is written for beginners. Follow the steps for your system.

### Step 0: Get the program (all systems)

You need the files of this repository. Choose one option:

- **ZIP download (no tools needed):** on the GitHub page click **Code** → **Download ZIP**,
  then extract the ZIP to a folder you can find again (for example your Desktop or
  home folder). The folder is called `MarkItDown_GUI-main` after extracting.
- **With git:** `git clone https://github.com/LinuxArchlover187/MarkItDown_GUI.git`

### macOS

Works on Apple Silicon and Intel Macs.

#### Step 1: Install Python 3

1. Open <https://www.python.org/downloads/macos/> and download the **macOS installer**
   (the `.pkg` file for the latest Python 3 release).
2. Open the `.pkg` file and click through the installer.
3. Check that the installation worked: open **Terminal** (press `⌘` + `Space`, type
   `Terminal`, press Enter) and run:

   ```sh
   python3 --version
   ```

   You should see something like `Python 3.13.x`.

#### Step 2: Start the app

1. Open the folder from Step 0 and double-click **`MarkItDown.app`**.
2. The first time, macOS may say the app is from an unidentified developer. This is
   expected, because the app is only ad-hoc signed. Then:
   - right-click (or Control-click) **`MarkItDown.app`** → **Open** → **Open**, or
   - open **System Settings → Privacy & Security** and click **Open Anyway**.
3. If the app asks whether to install `markitdown`, click **Yes**. This needs an internet
   connection and can take a few minutes.

If the app does not open at all, start it from Terminal instead. Go into the folder
first (type `cd `, drag the folder into the Terminal window, press Enter), then run:

```sh
python3 MarkItDown.py
```

#### Step 3 (optional): Put the app in the Dock

Drag **`MarkItDown.app`** onto the Dock. It then starts with a single click.

#### Troubleshooting (macOS)

| Problem | Solution |
|---|---|
| macOS asks to install "command line developer tools" | Choose **Install** and wait. This is only needed for the Terminal `python3` command, not for the app. |
| The app closes immediately | Start it from Terminal with `python3 MarkItDown.py` and read the error message. |
| `python3: command not found` | Install Python 3 from python.org (Step 1). |

### Windows

#### Step 1: Install Python 3

1. Open <https://www.python.org/downloads/windows/> and download the **Windows installer (64-bit)**.
2. Run the installer and **tick "Add python.exe to PATH"** at the bottom of the first page.
   This step is important.
3. Click **Install Now** and wait until it finishes.

#### Step 2: Start the app

1. Open the folder from Step 0 in the Explorer.
2. Double-click **`MarkItDown.pyw`**. The window **MarkItDown GUI** opens without a black
   console window.
3. If the app asks whether to install `markitdown`, click **Yes**. This needs an internet
   connection and can take a few minutes.

Windows may show a blue **"Windows protected your PC"** warning the first time. Click
**More info** → **Run anyway** if you trust this program.

If the app does not open, start it from the Command Prompt instead: open the folder in the
Explorer, click the address bar, type `cmd`, press Enter, then run:

```bat
python MarkItDown.py
```

#### Step 3 (optional): Create a desktop shortcut

Right-click **`MarkItDown.pyw`** → **Show more options** (Windows 11: **Show more options**) →
**Send to** → **Desktop (create shortcut)**.

#### Troubleshooting (Windows)

| Problem | Solution |
|---|---|
| `python` is not recognized as a command | Run the Python installer again and tick **Add python.exe to PATH**, or reinstall Python. |
| Nothing happens when double-clicking | Install Python from python.org first (Step 1). Windows Store versions of Python can behave differently. |
| `markitdown` installation fails | Check your internet connection and start the app again, or run `python -m pip install "markitdown[all]"` in the Command Prompt. |

### Linux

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
```

**Option B: without git (download a ZIP file)**

```sh
cd ~
curl -L -o MarkItDown_GUI.zip https://github.com/LinuxArchlover187/MarkItDown_GUI/archive/refs/heads/main.zip
unzip MarkItDown_GUI.zip
mv MarkItDown_GUI-main MarkItDown_GUI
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

## Settings

Click the **gear icon (⚙)** in the top right corner of the window. A drop-down menu opens.
Its first line shows the installed app version and Python version.

- **Colors** (German: *Farben*): choose one of five color schemes – Violet (default),
  Blue, Green, Amber or Light. The window changes color immediately, no restart needed.
  **Custom accent color …** lets you pick your own color for the progress bar, the
  category labels and the hover effects. Choosing a color scheme again resets the
  custom accent color.

- **Check & update markitdown …** (German: *markitdown prüfen & aktualisieren*):
  see [Updating](#updating).
- **Check & update Python version …** (German: *Python-Version prüfen &
  aktualisieren*): see [Updating Python](#updating-python).
- **Check & update app version …** (German: *App-Version prüfen & aktualisieren*):
  see [Updating](#updating).

Your color choice is saved in `~/.markitdown_gui_settings.json` (in your home folder)
and is used the next time you start the app. To go back to the default colors, choose
**Violet** or delete that file.

## Updating

- **The app itself:** click the gear icon → **Check & update app version …**. The app
  compares its version with the newest version on GitHub. If there is a newer one, click
  **Yes**: the app updates itself and restarts.
  - In a folder downloaded **with git**, the app runs `git pull`. If you changed files
    yourself, `git pull` may refuse; the app then shows the reason and changes nothing.
  - In a folder downloaded **as ZIP**, the app replaces `MarkItDown.py` with the new
    version.
  - On **macOS**, `MarkItDown.app` gets the new version as well and is signed again.

  You can also update by hand: run `git pull` in the program folder (on macOS followed by
  `./app_aktualisieren.sh`), or download the ZIP again and replace the folder.
- **The `markitdown` package:** click the gear icon → **Check & update markitdown …**.
  The app looks for compatible updates (version range `>=0.1,<0.2`) on PyPI and asks
  before installing. When a new version is installed, the app restarts by itself.

### Updating Python

Click the gear icon → **Check & update Python version …**. The app compares your Python
with the newest release on python.org.

- **Update within your Python series** (for example 3.13.2 → 3.13.9): this is offered
  first. The new version replaces the old one and `markitdown` stays installed. Click
  **Yes** to open the download page, then install it like in Step 1 of your system.
- **Newer Python series** (for example 3.13 → 3.15): install it from the download page as
  well. After installing, start the app again; it asks once to install `markitdown` for
  the new Python version. On macOS, `MarkItDown.app` uses the newest installed Python
  from python.org automatically.
- **Linux and Homebrew:** Python is updated with your package manager. The app shows the
  command, for example `sudo apt upgrade python3`, `sudo dnf upgrade python3`,
  `sudo pacman -Syu` or `brew upgrade python`.

The app never installs Python by itself; it only shows what is available and where to get it.

## Development

After changing `MarkItDown.py`, rebuild and re-sign the app:

```sh
./app_aktualisieren.sh
```

The script copies `MarkItDown.py` to `MarkItDown.app/Contents/Resources/Gui.py`
and re-signs the app. The app launcher uses the newest installed python.org Python.

To publish a new version, increase `APP_VERSION` at the top of `MarkItDown.py`
(for example from `"1.0.0"` to `"1.0.1"`), run `./app_aktualisieren.sh` and push to
`main`. Installed apps compare their own `APP_VERSION` with the one on GitHub.

## Requirements

- macOS, Windows or Linux with Python 3 (on Linux with Tk support)
- `markitdown[all]` (can be installed from within the interface)
- Optional: `ffmpeg` for audio transcription

## License

This GUI is released under the [MIT License](LICENSE).

It depends on Microsoft's [`markitdown`](https://github.com/microsoft/markitdown)
package, which is licensed separately (also MIT) and is downloaded from PyPI at
runtime — it is **not** bundled in this repository.

Parts of this project were created with the help of AI tools.
