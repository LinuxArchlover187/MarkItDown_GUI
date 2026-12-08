import importlib
import json
import locale
import os
import re
import ssl
import subprocess
import sys
import threading
import urllib.request
from importlib.metadata import PackageNotFoundError, version as paket_version


def _ist_deutsch(kennung):
    """True, wenn eine Sprachkennung (z. B. 'de_DE', 'de-AT', 'German_Germany') deutsch ist."""
    k = (kennung or "").strip().lower()
    return bool(re.match(r"de([-_.@:]|$)", k)) or k.startswith("german")


def _systemsprache():
    """'de' bei deutscher Systemsprache, sonst 'en'.

    Windows: Sprach-ID der Benutzeroberfläche. macOS: bevorzugte Sprachenliste
    der Systemeinstellungen (zuverlässiger als Umgebungsvariablen, wenn die App
    per Doppelklick startet). Sonst: LANGUAGE/LC_ALL/LANG bzw. Python-Locale.
    """
    try:
        if sys.platform == "win32":
            import ctypes
            sprach_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            return "de" if (sprach_id & 0x3FF) == 0x07 else "en"  # 0x07 = Deutsch

        if sys.platform == "darwin":
            ergebnis = subprocess.run(["defaults", "read", "-g", "AppleLanguages"],
                                      capture_output=True, text=True, timeout=5)
            treffer = re.search(r'"?([A-Za-z]{2,3}(?:[-_][A-Za-z0-9]+)*)"?', ergebnis.stdout)
            if treffer:
                return "de" if _ist_deutsch(treffer.group(1)) else "en"

        kandidaten = [os.environ.get(v) for v in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")]
        try:
            kandidaten.append(locale.getlocale()[0])
        except (ValueError, TypeError):
            pass
        for kandidat in kandidaten:
            if kandidat:
                erste = kandidat.split(":")[0]   # LANGUAGE kann "de:en" sein
                return "de" if _ist_deutsch(erste) else "en"
    except Exception:
        pass
    return "en"


# Sprache des Systems: Deutsch bei deutschem System, sonst Englisch.
SPRACHE = _systemsprache()

TEXTE = {
    "de": {
        "tk_linux": "MarkItDown GUI braucht tkinter. Installation je nach Distribution:\n"
                    "  Debian/Ubuntu: sudo apt install python3-tk\n"
                    "  Fedora:        sudo dnf install python3-tkinter\n"
                    "  Arch:          sudo pacman -S tk",
        "tk_sonst": "MarkItDown GUI braucht tkinter. Bitte Python von python.org "
                    "mit Tk-Unterstützung installieren.",
        "untertitel": "Dokumente in Markdown umwandeln",
        "keine_datei": "Noch keine Dateien ausgewählt",
        "kat_dokumente": "Dokumente",
        "kat_web": "Web & Daten",
        "kat_medien": "Medien",
        "kat_sonstiges": "Sonstiges",
        "liste_dokumente": "PDF · Word · PowerPoint · Excel · Outlook (.msg)",
        "liste_web": "HTML · CSV · JSON · XML",
        "liste_medien": "Bilder (mit OCR) · Audio (WAV, MP3)",
        "liste_sonstiges": "EPUB · ZIP-Archive · Textdateien",
        "button": "Dateien auswählen & konvertieren",
        "update_link": "Auf Updates prüfen",
        "bereit": "Bereit",
        "nicht_installiert": "markitdown ist nicht installiert – Klick auf den Button startet die Installation",
        "install_titel": "MarkItDown fehlt",
        "install_frage": "Das Python-Paket „markitdown“ ist auf diesem Computer nicht installiert.\n\n"
                         "Jetzt automatisch installieren?\n"
                         "(benötigt Internet, kann einige Minuten dauern)",
        "install_abgelehnt": "Ohne markitdown ist keine Konvertierung möglich",
        "installiere": "Installiere markitdown … (kann einige Minuten dauern)",
        "venv_fertig": "✓ Installiert – Programm startet neu …",
        "neustart_fehler": "✓ Update installiert – bitte das Programm manuell neu starten ({fehler})",
        "wort_update": "Update",
        "wort_installation": "Installation",
        "update_neustart": "✓ Update installiert – Programm startet neu …",
        "download_titel": "Download abgeschlossen",
        "bereit_msg": "markitdown wurde heruntergeladen und installiert.\n\nDu kannst jetzt Dateien konvertieren.",
        "bereit_status": "✓ markitdown installiert – bereit",
        "neustart_status": "Installation abgeschlossen – bitte das Programm neu starten",
        "neustart_msg": "markitdown wurde heruntergeladen und installiert.\n\nBitte starte das Programm neu.",
        "unbekannter_fehler": "unbekannter Fehler",
        "hinweis_venv": "python3-venv installieren (z. B. sudo apt install python3-venv)",
        "hinweis_pip": "python3-pip installieren (z. B. sudo apt install python3-pip)",
        "fehlgeschlagen": "✗ {aktion} fehlgeschlagen: {detail}",
        "suche_updates": "Suche nach Updates …",
        "pruefung_fehler_titel": "Update-Prüfung fehlgeschlagen",
        "pruefung_fehler_frage": "Die neueste Version konnte nicht ermittelt werden (Internet?).\n\n"
                                 "Installierte Version: {aktuell}\n\n"
                                 "Trotzdem versuchen zu aktualisieren?",
        "pruefung_abgebrochen": "Update-Prüfung abgebrochen",
        "unbekannt": "unbekannt",
        "aktuell_status": "✓ Bereits aktuell (Version {aktuell})",
        "aktuell_titel": "Aktuell",
        "aktuell_msg": "Du hast bereits die neueste Version ({aktuell}).",
        "verfuegbar_titel": "Update verfügbar",
        "verfuegbar_msg": "Neue Version verfügbar: {neueste}\n"
                          "Installiert: {aktuell}\n\n"
                          "Jetzt aktualisieren?\n(nach dem Update das Programm neu starten)",
        "update_abgebrochen": "Update abgebrochen",
        "update_installiert": "Installiere Update … (kann einige Minuten dauern)",
        "erfolg_status": "✓ Update auf Version {aktuell} erfolgreich",
        "erfolg_titel": "Update erfolgreich",
        "erfolg_msg": "Das Update wurde installiert.\nAktuelle Version: {aktuell}",
        "nicht_uebernommen_status": "⚠ Update nicht übernommen",
        "nicht_uebernommen_titel": "Update nicht übernommen",
        "nicht_uebernommen_msg": "Das Update auf Version {ziel} ist nicht aktiv.\n"
                                 "Installiert: {aktuell}.\n\n"
                                 "Bitte erneut „Auf Updates prüfen“ oder das Programm vollständig neu starten.",
        "keine_neuere": "Keine neuere Version installiert (Version {aktuell})",
        "konvertiere": "Konvertiere Datei {nummer} von {gesamt} …",
        "konvertiert_ok": "✓ {ok} von {gesamt} Datei(en) konvertiert",
        "konvertiert_fehler": "{ok} von {gesamt} konvertiert – {fehler} Fehler",
        "fehler_titel": "Fehler bei einigen Dateien",
        "und_weitere": "… und {anzahl} weitere",
        "waehlen_titel": "Dateien auswählen (Mehrfachauswahl möglich)",
        "zu_viele_titel": "Zu viele Dateien",
        "zu_viele_msg": "Bitte höchstens {anzahl} Dateien auf einmal auswählen.\n"
                        "Du hast {gewaehlt} ausgewählt.",
        "speichern_als": "Markdown speichern als",
        "abgebrochen": "Speichern abgebrochen",
        "zielordner": "Zielordner für die Markdown-Dateien",
    },
    "en": {
        "tk_linux": "MarkItDown GUI needs tkinter. Install it depending on your distribution:\n"
                    "  Debian/Ubuntu: sudo apt install python3-tk\n"
                    "  Fedora:        sudo dnf install python3-tkinter\n"
                    "  Arch:          sudo pacman -S tk",
        "tk_sonst": "MarkItDown GUI needs tkinter. Please install Python from python.org "
                    "with Tk support.",
        "untertitel": "Convert documents to Markdown",
        "keine_datei": "No files selected yet",
        "kat_dokumente": "Documents",
        "kat_web": "Web & Data",
        "kat_medien": "Media",
        "kat_sonstiges": "Other",
        "liste_dokumente": "PDF · Word · PowerPoint · Excel · Outlook (.msg)",
        "liste_web": "HTML · CSV · JSON · XML",
        "liste_medien": "Images (with OCR) · Audio (WAV, MP3)",
        "liste_sonstiges": "EPUB · ZIP archives · Text files",
        "button": "Select files & convert",
        "update_link": "Check for updates",
        "bereit": "Ready",
        "nicht_installiert": "markitdown is not installed – click the button to start the installation",
        "install_titel": "MarkItDown missing",
        "install_frage": "The Python package “markitdown” is not installed on this computer.\n\n"
                         "Install it automatically now?\n"
                         "(requires internet, may take a few minutes)",
        "install_abgelehnt": "Without markitdown no conversion is possible",
        "installiere": "Installing markitdown … (may take a few minutes)",
        "venv_fertig": "✓ Installed – program is restarting …",
        "neustart_fehler": "✓ Update installed – please restart the program manually ({fehler})",
        "wort_update": "Update",
        "wort_installation": "Installation",
        "update_neustart": "✓ Update installed – program is restarting …",
        "download_titel": "Download complete",
        "bereit_msg": "markitdown was downloaded and installed.\n\nYou can now convert files.",
        "bereit_status": "✓ markitdown installed – ready",
        "neustart_status": "Installation complete – please restart the program",
        "neustart_msg": "markitdown was downloaded and installed.\n\nPlease restart the program.",
        "unbekannter_fehler": "unknown error",
        "hinweis_venv": "install python3-venv (e.g. sudo apt install python3-venv)",
        "hinweis_pip": "install python3-pip (e.g. sudo apt install python3-pip)",
        "fehlgeschlagen": "✗ {aktion} failed: {detail}",
        "suche_updates": "Searching for updates …",
        "pruefung_fehler_titel": "Update check failed",
        "pruefung_fehler_frage": "The latest version could not be determined (internet?).\n\n"
                                 "Installed version: {aktuell}\n\n"
                                 "Try to update anyway?",
        "pruefung_abgebrochen": "Update check cancelled",
        "unbekannt": "unknown",
        "aktuell_status": "✓ Already up to date (version {aktuell})",
        "aktuell_titel": "Up to date",
        "aktuell_msg": "You already have the latest version ({aktuell}).",
        "verfuegbar_titel": "Update available",
        "verfuegbar_msg": "New version available: {neueste}\n"
                          "Installed: {aktuell}\n\n"
                          "Update now?\n(restart the program after the update)",
        "update_abgebrochen": "Update cancelled",
        "update_installiert": "Installing update … (may take a few minutes)",
        "erfolg_status": "✓ Update to version {aktuell} successful",
        "erfolg_titel": "Update successful",
        "erfolg_msg": "The update was installed.\nCurrent version: {aktuell}",
        "nicht_uebernommen_status": "⚠ Update not applied",
        "nicht_uebernommen_titel": "Update not applied",
        "nicht_uebernommen_msg": "The update to version {ziel} is not active.\n"
                                 "Installed: {aktuell}.\n\n"
                                 "Please use “Check for updates” again or fully restart the program.",
        "keine_neuere": "No newer version installed (version {aktuell})",
        "konvertiere": "Converting file {nummer} of {gesamt} …",
        "konvertiert_ok": "✓ {ok} of {gesamt} file(s) converted",
        "konvertiert_fehler": "{ok} of {gesamt} converted – {fehler} errors",
        "fehler_titel": "Errors in some files",
        "und_weitere": "… and {anzahl} more",
        "waehlen_titel": "Select files (multiple selection possible)",
        "zu_viele_titel": "Too many files",
        "zu_viele_msg": "Please select at most {anzahl} files at once.\n"
                        "You selected {gewaehlt}.",
        "speichern_als": "Save Markdown as",
        "abgebrochen": "Save cancelled",
        "zielordner": "Target folder for the Markdown files",
    },
}


def t(schluessel, **werte):
    """Text in der erkannten Sprache (Englisch als Ersatz, falls ein Schlüssel fehlt)."""
    satz = TEXTE.get(SPRACHE, TEXTE["en"]).get(schluessel) or TEXTE["en"][schluessel]
    return satz.format(**werte) if werte else satz


# tkinter fehlt auf manchen Linux-Systemen (eigenes Paket) – dann freundlich beenden.
try:
    import tkinter as tk
    from tkinter import filedialog, messagebox
except ImportError:
    if sys.platform.startswith("linux"):
        print(t("tk_linux"), file=sys.stderr)
    else:
        print(t("tk_sonst"), file=sys.stderr)
    sys.exit(1)

# markitdown darf beim Start fehlen – die GUI bietet dann die Installation an.
try:
    from markitdown import MarkItDown
except ImportError:
    MarkItDown = None

# packaging gehört zu pip dazu; fehlt es, wird der Versionsvergleich übersprungen.
try:
    from packaging.specifiers import SpecifierSet
    from packaging.version import InvalidVersion, Version
except ImportError:
    SpecifierSet = Version = InvalidVersion = None

# Farbschema (dunkles Theme mit Violett-Akzent)
BG = "#1e1e2e"
CARD = "#2a2a3e"
ACCENT = "#7c6ff0"
ACCENT_HOVER = "#9487ff"
TEXT = "#e6e6f0"
SUBTEXT = "#9a9ab2"
SUCCESS = "#4caf82"
ERROR = "#e06c75"
BUTTON_BG = "#2a2a3e"        # Hauptbutton: dunkel, passend zum Hintergrund (wie CARD)
BUTTON_HOVER = "#353550"     # Hauptbutton beim Überfahren

# Schriftart: native Systemschrift je Plattform (Windows: Segoe UI, sonst Helvetica).
FONT = "Segoe UI" if sys.platform == "win32" else "Helvetica"

# Limit pro Durchgang, damit das Programm nicht überlastet wird
MAX_DATEIEN = 20

# Versionsspanne: nur kompatible Updates der 0.1.x-Reihe automatisch zulassen.
# Obergrenze erst anheben, wenn eine neue markitdown-Version selbst getestet wurde.
MARKITDOWN_PAKET = "markitdown[all]"   # Paketname inkl. Extras für die Installation
MARKITDOWN_SPANNE = ">=0.1,<0.2"        # erlaubte Versionsspanne (kompatible Updates)
MARKITDOWN_SPEC = MARKITDOWN_PAKET + MARKITDOWN_SPANNE

# Merkdatei, um nach einem Update beim nächsten Start das Ergebnis zu prüfen.
UPDATE_MARKER = os.path.join(os.path.expanduser("~"), ".markitdown_gui_update.json")

# Eigene Python-Umgebung für Systeme, die pip ins System-Python sperren (PEP 668,
# z. B. aktuelles Debian/Ubuntu/Fedora oder Homebrew-Python).
VENV_DIR = os.path.join(os.path.expanduser("~"), ".local", "share", "markitdown-gui", "venv")
if sys.platform == "win32":
    VENV_PYTHON = os.path.join(VENV_DIR, "Scripts", "python.exe")
else:
    VENV_PYTHON = os.path.join(VENV_DIR, "bin", "python")
PEP668_MARKER = "externally-managed-environment"


def _losgeloest_kwargs():
    """Popen-Argumente, damit die neue Instanz unabhängig vom alten Prozess läuft."""
    if sys.platform == "win32":
        return {"creationflags": subprocess.DETACHED_PROCESS
                | subprocess.CREATE_NEW_PROCESS_GROUP}
    return {}


# Liegt markitdown nur in der eigenen Umgebung, mit deren Python neu starten.
if (MarkItDown is None and os.path.exists(VENV_PYTHON)
        and os.path.realpath(sys.executable) != os.path.realpath(VENV_PYTHON)):
    subprocess.Popen([VENV_PYTHON, os.path.abspath(sys.argv[0])], **_losgeloest_kwargs())
    sys.exit(0)

installation_laeuft = False
konvertierung_laeuft = False


def installierte_version():
    """Aktuell installierte markitdown-Version als String – oder None."""
    try:
        return paket_version("markitdown")
    except PackageNotFoundError:
        return None


def _neueste_aus_liste(versionen):
    """Größte Version aus einer Liste, die in die erlaubte Spanne passt."""
    if Version is None:
        return None
    spec = SpecifierSet(MARKITDOWN_SPANNE)
    beste = None
    for roh in versionen:
        try:
            ver = Version(str(roh).strip())
        except InvalidVersion:
            continue
        if ver.is_prerelease:
            continue
        if ver in spec and (beste is None or ver > beste):
            beste = ver
    return str(beste) if beste is not None else None


def neueste_kompatible_version():
    """Neueste in der Spanne erlaubte Version von PyPI – oder None bei Fehler.

    Zuerst die PyPI-JSON-API (mit certifi-Zertifikaten, falls vorhanden, weil
    das python.org-Python sonst Zertifikatsfehler wirft), sonst „pip index“.
    """
    try:
        try:
            import certifi
            ctx = ssl.create_default_context(cafile=certifi.where())
        except Exception:
            ctx = ssl.create_default_context()
        with urllib.request.urlopen(
                "https://pypi.org/pypi/markitdown/json", timeout=10, context=ctx) as antwort:
            daten = json.load(antwort)
        treffer = _neueste_aus_liste(daten.get("releases", {}).keys())
        if treffer:
            return treffer
    except Exception:
        pass

    # Fallback: pip kennt eigene Zertifikate und funktioniert auch ohne certifi.
    try:
        ergebnis = subprocess.run(
            [sys.executable, "-m", "pip", "index", "versions", "markitdown"],
            capture_output=True, text=True)
        for zeile in ergebnis.stdout.splitlines():
            if zeile.lower().startswith("available versions:"):
                return _neueste_aus_liste(zeile.split(":", 1)[1].split(","))
    except Exception:
        pass
    return None


def markitdown_installieren(upgrade=False):
    """Läuft im Hintergrund-Thread, damit die GUI nicht einfriert."""
    cmd = [sys.executable, "-m", "pip", "install", MARKITDOWN_SPEC]
    if upgrade:
        cmd.append("--upgrade")
    ergebnis = subprocess.run(cmd, capture_output=True, text=True)
    if ergebnis.returncode != 0 and PEP668_MARKER in (ergebnis.stderr or ""):
        # System-Python ist gesperrt: Installation in die eigene Umgebung verlagern.
        ergebnis = venv_installieren(upgrade)
        root.after(0, venv_fertig, ergebnis, upgrade)
        return
    if ergebnis.returncode != 0:
        # Ohne Schreibrechte ins System-Python: ins Benutzerverzeichnis installieren
        ergebnis = subprocess.run(cmd + ["--user"], capture_output=True, text=True)
    root.after(0, installation_fertig, ergebnis, upgrade)


def venv_installieren(upgrade=False):
    """Legt bei Bedarf eine eigene Umgebung an und installiert markitdown dort.

    Gibt ein Ergebnis mit returncode/stderr zurück (wie subprocess.run).
    """
    if not os.path.exists(VENV_PYTHON):
        os.makedirs(os.path.dirname(VENV_DIR), exist_ok=True)
        anlage = subprocess.run([sys.executable, "-m", "venv", VENV_DIR],
                                capture_output=True, text=True)
        if anlage.returncode != 0:
            return anlage
    cmd = [VENV_PYTHON, "-m", "pip", "install", MARKITDOWN_SPEC]
    if upgrade:
        cmd.append("--upgrade")
    return subprocess.run(cmd, capture_output=True, text=True)


def venv_fertig(ergebnis, upgrade=False):
    """Nach Installation in der eigenen Umgebung: mit deren Python neu starten."""
    global installation_laeuft
    if ergebnis.returncode != 0:
        installation_fertig(ergebnis, upgrade)  # zeigt den Fehler an
        installation_laeuft = False
        return
    installation_laeuft = False
    status_label.config(text=t("venv_fertig"), fg=SUCCESS)
    root.after(1500, lambda: neustart_nach_update(VENV_PYTHON))


def neustart_nach_update(python=None):
    """Startet eine neue Instanz der App und beendet die aktuelle.

    Ein bereits importiertes Modul lässt sich im laufenden Prozess nicht
    zuverlässig austauschen – darum wird die App nach dem Update neu gestartet.
    ``python`` gibt das Python an, mit dem neu gestartet wird (Standard: aktuelles).
    """
    skript = os.path.abspath(sys.argv[0])
    # macOS-App: Gui.py liegt in MarkItDown.app/Contents/Resources/
    bundle = os.path.dirname(os.path.dirname(os.path.dirname(skript)))
    try:
        if python is None and sys.platform == "darwin" and bundle.endswith(".app"):
            # "open -n" startet das Bundle über den Launcher (mit arch -arm64).
            subprocess.Popen(["open", "-n", bundle])
        else:
            subprocess.Popen([python or sys.executable, skript], **_losgeloest_kwargs())
    except OSError as fehler:
        status_label.config(text=t("neustart_fehler", fehler=fehler), fg=ERROR)
        return
    root.destroy()  # beendet mainloop, die alte Instanz schließt sich


def installation_fertig(ergebnis, upgrade=False):
    global MarkItDown, installation_laeuft
    installation_laeuft = False
    aktion = t("wort_update") if upgrade else t("wort_installation")
    if ergebnis.returncode == 0:
        if upgrade:
            # Nach dem Update automatisch neu starten; die Start-Prüfung meldet
            # danach, ob die neue Version aktiv ist.
            status_label.config(text=t("update_neustart"), fg=SUCCESS)
            root.after(1500, neustart_nach_update)
            return
        importlib.invalidate_caches()
        try:
            from markitdown import MarkItDown as MD
            MarkItDown = MD
            status_label.config(text=t("bereit_status"), fg=SUCCESS)
            messagebox.showinfo(t("download_titel"), t("bereit_msg"))
        except ImportError:
            status_label.config(text=t("neustart_status"), fg=SUCCESS)
            messagebox.showinfo(t("download_titel"), t("neustart_msg"))
    else:
        stderr = ergebnis.stderr or ""
        zeilen = stderr.strip().splitlines()
        detail = zeilen[-1] if zeilen else t("unbekannter_fehler")
        if "ensurepip" in stderr or "No module named venv" in stderr:
            detail = t("hinweis_venv")
        elif "No module named pip" in stderr:
            detail = t("hinweis_pip")
        status_label.config(text=t("fehlgeschlagen", aktion=aktion, detail=detail), fg=ERROR)


def installation_anbieten():
    global installation_laeuft
    if not messagebox.askyesno(t("install_titel"), t("install_frage")):
        status_label.config(text=t("install_abgelehnt"), fg=ERROR)
        return
    installation_laeuft = True
    status_label.config(text=t("installiere"), fg=SUBTEXT)
    threading.Thread(target=markitdown_installieren, daemon=True).start()


def auf_updates_pruefen(event=None):
    """Schritt 1: im Hintergrund prüfen, ob es überhaupt eine neuere Version gibt."""
    global installation_laeuft
    if installation_laeuft or konvertierung_laeuft:
        return
    if MarkItDown is None:
        installation_anbieten()
        return
    installation_laeuft = True  # blockiert Doppelklicks während der Prüfung
    status_label.config(text=t("suche_updates"), fg=SUBTEXT)
    threading.Thread(target=version_pruefen_worker, daemon=True).start()


def version_pruefen_worker():
    neueste = neueste_kompatible_version()
    root.after(0, version_pruefung_fertig, neueste)


def version_pruefung_fertig(neueste):
    """Schritt 2: Ergebnis der Prüfung auswerten und ggf. das Update anbieten."""
    global installation_laeuft
    installation_laeuft = False
    aktuell = installierte_version()

    if neueste is None:
        # Neueste Version nicht ermittelbar (kein Internet / Fehler).
        if messagebox.askyesno(
                t("pruefung_fehler_titel"),
                t("pruefung_fehler_frage", aktuell=aktuell or t("unbekannt"))):
            update_starten(None)
        else:
            status_label.config(text=t("pruefung_abgebrochen"), fg=SUBTEXT)
        return

    if aktuell and Version is not None and Version(aktuell) >= Version(neueste):
        status_label.config(text=t("aktuell_status", aktuell=aktuell), fg=SUCCESS)
        messagebox.showinfo(t("aktuell_titel"), t("aktuell_msg", aktuell=aktuell))
        return

    if messagebox.askyesno(
            t("verfuegbar_titel"),
            t("verfuegbar_msg", neueste=neueste, aktuell=aktuell or t("unbekannt"))):
        update_starten(neueste)
    else:
        status_label.config(text=t("update_abgebrochen"), fg=SUBTEXT)


def update_starten(ziel):
    """Schritt 3: Update anstoßen und Ziel für die Prüfung nach dem Neustart merken."""
    global installation_laeuft
    update_geplant_merken(installierte_version(), ziel)
    installation_laeuft = True
    status_label.config(text=t("update_installiert"), fg=SUBTEXT)
    threading.Thread(target=markitdown_installieren, kwargs={"upgrade": True},
                     daemon=True).start()


def update_geplant_merken(vorher, ziel):
    """Speichert vor dem Update Ausgangs- und Zielversion für die Start-Prüfung."""
    try:
        with open(UPDATE_MARKER, "w", encoding="utf-8") as f:
            json.dump({"vorher": vorher, "ziel": ziel}, f)
    except OSError:
        pass


def update_ergebnis_pruefen():
    """Beim Start: prüft, ob ein zuvor angestoßenes Update angekommen ist."""
    if not os.path.exists(UPDATE_MARKER):
        return
    try:
        with open(UPDATE_MARKER, encoding="utf-8") as f:
            daten = json.load(f)
    except (OSError, ValueError):
        daten = {}
    try:
        os.remove(UPDATE_MARKER)  # nur einmal melden
    except OSError:
        pass

    vorher = daten.get("vorher")
    ziel = daten.get("ziel")
    aktuell = installierte_version()

    erfolg = False
    if aktuell and Version is not None:
        if ziel and Version(aktuell) >= Version(ziel):
            erfolg = True
        elif vorher and Version(aktuell) > Version(vorher):
            erfolg = True

    if erfolg:
        status_label.config(text=t("erfolg_status", aktuell=aktuell), fg=SUCCESS)
        messagebox.showinfo(t("erfolg_titel"), t("erfolg_msg", aktuell=aktuell))
    elif ziel:
        status_label.config(text=t("nicht_uebernommen_status"), fg=ERROR)
        messagebox.showwarning(
            t("nicht_uebernommen_titel"),
            t("nicht_uebernommen_msg", ziel=ziel, aktuell=aktuell or t("unbekannt")))
    else:
        # Update versucht, aber kein Ziel bekannt und keine Änderung erkennbar.
        status_label.config(
            text=t("keine_neuere", aktuell=aktuell or t("unbekannt")),
            fg=SUBTEXT)


def freier_zielpfad(ordner, name):
    """Gibt einen .md-Pfad zurück, der keine vorhandene Datei überschreibt."""
    ziel = os.path.join(ordner, f"{name}.md")
    nr = 2
    while os.path.exists(ziel):
        ziel = os.path.join(ordner, f"{name}_{nr}.md")
        nr += 1
    return ziel


def konvertieren_worker(pfade, ziel_datei=None, ziel_ordner=None):
    """Läuft im Hintergrund-Thread; eine fehlerhafte Datei bricht den Stapel nicht ab."""
    md = MarkItDown(enable_plugins=False)
    fehler = []
    for nummer, quelle in enumerate(pfade, 1):
        name = os.path.basename(quelle)
        root.after(0, fortschritt_anzeigen, nummer, len(pfade), name)
        try:
            ergebnis = md.convert(quelle)
            # Gegen API-Änderungen abgesichert: neuere markitdown-Versionen
            # könnten das Attribut umbenennen (z. B. in .markdown).
            text = getattr(ergebnis, "text_content", None)
            if text is None:
                text = getattr(ergebnis, "markdown", None)
            if text is None:
                text = str(ergebnis)
            ziel = ziel_datei or freier_zielpfad(
                ziel_ordner, os.path.splitext(name)[0])
            with open(ziel, "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            fehler.append(f"{name}: {e}")
    root.after(0, konvertierung_fertig, len(pfade), fehler)


def fortschritt_anzeigen(nummer, gesamt, name):
    datei_label.config(text=f"📄  {name}", fg=TEXT)
    status_label.config(text=t("konvertiere", nummer=nummer, gesamt=gesamt), fg=SUBTEXT)


def konvertierung_fertig(gesamt, fehler):
    global konvertierung_laeuft
    konvertierung_laeuft = False
    ok = gesamt - len(fehler)
    if not fehler:
        status_label.config(text=t("konvertiert_ok", ok=ok, gesamt=gesamt), fg=SUCCESS)
    else:
        status_label.config(
            text=t("konvertiert_fehler", ok=ok, gesamt=gesamt, fehler=len(fehler)), fg=ERROR)
        meldung = "\n".join(fehler[:10])
        if len(fehler) > 10:
            meldung += "\n" + t("und_weitere", anzahl=len(fehler) - 10)
        messagebox.showwarning(t("fehler_titel"), meldung)


def datei_waehlen(event=None):
    global konvertierung_laeuft
    if installation_laeuft or konvertierung_laeuft:
        return
    if MarkItDown is None:
        installation_anbieten()
        return

    pfade = filedialog.askopenfilenames(title=t("waehlen_titel"))
    if not pfade:
        return
    if len(pfade) > MAX_DATEIEN:
        messagebox.showwarning(
            t("zu_viele_titel"),
            t("zu_viele_msg", anzahl=MAX_DATEIEN, gewaehlt=len(pfade)))
        return

    if len(pfade) == 1:
        name = os.path.splitext(os.path.basename(pfade[0]))[0]
        ziel = filedialog.asksaveasfilename(
            title=t("speichern_als"),
            defaultextension=".md",
            initialfile=f"{name}.md",
        )
        if not ziel:
            status_label.config(text=t("abgebrochen"), fg=SUBTEXT)
            return
        argumente = {"ziel_datei": ziel}
    else:
        ordner = filedialog.askdirectory(title=t("zielordner"))
        if not ordner:
            status_label.config(text=t("abgebrochen"), fg=SUBTEXT)
            return
        argumente = {"ziel_ordner": ordner}

    konvertierung_laeuft = True
    threading.Thread(target=konvertieren_worker, args=(list(pfade),),
                     kwargs=argumente, daemon=True).start()


# Auf Windows mit Bildschirmskalierung wirkt Tkinter sonst unscharf. DPI-Awareness
# muss vor dem Erzeugen des Fensters gesetzt werden, damit Tk die echte DPI nutzt.
if sys.platform == "win32":
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

root = tk.Tk()
root.title("MarkItDown GUI")
root.geometry("480x460")
root.configure(bg=BG)
root.resizable(False, False)

# Kopfbereich
tk.Label(root, text="MarkItDown GUI", font=(FONT, 26, "bold"),
         bg=BG, fg=TEXT).pack(pady=(28, 2))
tk.Label(root, text=t("untertitel"),
         font=(FONT, 13), bg=BG, fg=SUBTEXT).pack()

# Datei-Karte
card = tk.Frame(root, bg=CARD)
card.pack(fill="x", padx=32, pady=(24, 0), ipady=18)

datei_label = tk.Label(card, text=t("keine_datei"),
                       font=(FONT, 13), bg=CARD, fg=SUBTEXT)
datei_label.pack(pady=(14, 8))

# Unterstützte Formate (Quelle: github.com/microsoft/markitdown)
formate = [
    (t("kat_dokumente"), t("liste_dokumente")),
    (t("kat_web"), t("liste_web")),
    (t("kat_medien"), t("liste_medien")),
    (t("kat_sonstiges"), t("liste_sonstiges")),
]
format_frame = tk.Frame(card, bg=CARD)
format_frame.pack(pady=(0, 4))
for zeile, (kategorie, liste) in enumerate(formate):
    tk.Label(format_frame, text=kategorie, font=(FONT, 11, "bold"),
             bg=CARD, fg=ACCENT_HOVER, anchor="e", width=11).grid(
        row=zeile, column=0, sticky="e", padx=(0, 8), pady=1)
    tk.Label(format_frame, text=liste, font=(FONT, 11),
             bg=CARD, fg=SUBTEXT, anchor="w").grid(
        row=zeile, column=1, sticky="w", pady=1)

# Button (Label statt tk.Button, damit die Farbe auch auf macOS sichtbar ist)
btn = tk.Label(root, text=t("button"),
               font=(FONT, 14, "bold"), bg=BUTTON_BG, fg="white",
               padx=24, pady=12)
btn.pack(pady=24)
try:
    btn.config(cursor="pointinghand")  # macOS
except tk.TclError:
    btn.config(cursor="hand2")  # Windows / Linux
btn.bind("<Button-1>", datei_waehlen)
btn.bind("<Enter>", lambda e: btn.config(bg=BUTTON_HOVER))
btn.bind("<Leave>", lambda e: btn.config(bg=BUTTON_BG))

# Update-Link (dezent unter dem Button)
update_link = tk.Label(root, text=t("update_link"),
                       font=(FONT, 11, "underline"), bg=BG, fg=SUBTEXT)
update_link.pack()
try:
    update_link.config(cursor="pointinghand")  # macOS
except tk.TclError:
    update_link.config(cursor="hand2")  # Windows / Linux
update_link.bind("<Button-1>", auf_updates_pruefen)
update_link.bind("<Enter>", lambda e: update_link.config(fg=ACCENT_HOVER))
update_link.bind("<Leave>", lambda e: update_link.config(fg=SUBTEXT))

# Statuszeile
status_label = tk.Label(root, text=t("bereit"), font=(FONT, 12),
                        bg=BG, fg=SUBTEXT, wraplength=420)
status_label.pack(side="bottom", pady=(12, 16))

if MarkItDown is None:
    status_label.config(text=t("nicht_installiert"), fg=ERROR)

# Fenstergröße an den tatsächlichen Inhalt anpassen, statt sie fest zu verdrahten.
# Unter Windows rendern die Schriften größer; mit fester Höhe würden der
# Update-Link und die Statuszeile sonst aneinanderstoßen ("Bereit" unlesbar).
# Auf Windows zusätzlich die Breite an die Bildschirmskalierung anpassen, damit der
# Inhalt bei 125/150 % nicht zu eng wird (Schriften skaliert Tk bereits selbst).
# Etwas Puffer, damit auch mehrzeilige Statusmeldungen Platz haben (nicht skalierbar).
root.update_idletasks()
if sys.platform == "win32":
    skala = root.winfo_fpixels("1i") / 96.0  # 1.0 bei 100 %, 1.5 bei 150 %
else:
    skala = 1.0
breite = int(480 * skala)
root.geometry(f"{breite}x{root.winfo_reqheight() + int(24 * skala)}")

# Nach einem Update beim nächsten Start das Ergebnis prüfen (Fenster zuerst zeigen).
root.after(400, update_ergebnis_pruefen)

root.mainloop()
