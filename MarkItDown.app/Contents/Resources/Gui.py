import importlib
import json
import os
import ssl
import subprocess
import sys
import threading
import urllib.request
from importlib.metadata import PackageNotFoundError, version as paket_version

# tkinter fehlt auf manchen Linux-Systemen (eigenes Paket) – dann freundlich beenden.
try:
    import tkinter as tk
    from tkinter import filedialog, messagebox
except ImportError:
    if sys.platform.startswith("linux"):
        print("MarkItDown GUI braucht tkinter. Installation je nach Distribution:\n"
              "  Debian/Ubuntu: sudo apt install python3-tk\n"
              "  Fedora:        sudo dnf install python3-tkinter\n"
              "  Arch:          sudo pacman -S tk", file=sys.stderr)
    else:
        print("MarkItDown GUI braucht tkinter. Bitte Python von python.org "
              "mit Tk-Unterstützung installieren.", file=sys.stderr)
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
    status_label.config(text="✓ Installiert – Programm startet neu …", fg=SUCCESS)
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
        status_label.config(
            text=f"✓ Update installiert – bitte das Programm manuell neu starten ({fehler})",
            fg=ERROR)
        return
    root.destroy()  # beendet mainloop, die alte Instanz schließt sich


def installation_fertig(ergebnis, upgrade=False):
    global MarkItDown, installation_laeuft
    installation_laeuft = False
    aktion = "Update" if upgrade else "Installation"
    if ergebnis.returncode == 0:
        if upgrade:
            # Nach dem Update automatisch neu starten; die Start-Prüfung meldet
            # danach, ob die neue Version aktiv ist.
            status_label.config(text="✓ Update installiert – Programm startet neu …",
                                fg=SUCCESS)
            root.after(1500, neustart_nach_update)
            return
        importlib.invalidate_caches()
        try:
            from markitdown import MarkItDown as MD
            MarkItDown = MD
            status_label.config(text="✓ markitdown installiert – bereit", fg=SUCCESS)
            messagebox.showinfo(
                "Download abgeschlossen",
                "markitdown wurde heruntergeladen und installiert.\n\n"
                "Du kannst jetzt Dateien konvertieren.")
        except ImportError:
            status_label.config(text="Installation abgeschlossen – bitte das Programm neu starten",
                                fg=SUCCESS)
            messagebox.showinfo(
                "Download abgeschlossen",
                "markitdown wurde heruntergeladen und installiert.\n\n"
                "Bitte starte das Programm neu.")
    else:
        stderr = ergebnis.stderr or ""
        zeilen = stderr.strip().splitlines()
        detail = zeilen[-1] if zeilen else "unbekannter Fehler"
        if "ensurepip" in stderr or "No module named venv" in stderr:
            detail = "python3-venv installieren (z. B. sudo apt install python3-venv)"
        elif "No module named pip" in stderr:
            detail = "python3-pip installieren (z. B. sudo apt install python3-pip)"
        status_label.config(text=f"✗ {aktion} fehlgeschlagen: {detail}", fg=ERROR)


def installation_anbieten():
    global installation_laeuft
    if not messagebox.askyesno(
            "MarkItDown fehlt",
            "Das Python-Paket „markitdown“ ist auf diesem Computer nicht installiert.\n\n"
            "Jetzt automatisch installieren?\n"
            "(benötigt Internet, kann einige Minuten dauern)"):
        status_label.config(text="Ohne markitdown ist keine Konvertierung möglich", fg=ERROR)
        return
    installation_laeuft = True
    status_label.config(text="Installiere markitdown … (kann einige Minuten dauern)", fg=SUBTEXT)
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
    status_label.config(text="Suche nach Updates …", fg=SUBTEXT)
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
                "Update-Prüfung fehlgeschlagen",
                "Die neueste Version konnte nicht ermittelt werden (Internet?).\n\n"
                f"Installierte Version: {aktuell or 'unbekannt'}\n\n"
                "Trotzdem versuchen zu aktualisieren?"):
            update_starten(None)
        else:
            status_label.config(text="Update-Prüfung abgebrochen", fg=SUBTEXT)
        return

    if aktuell and Version is not None and Version(aktuell) >= Version(neueste):
        status_label.config(text=f"✓ Bereits aktuell (Version {aktuell})", fg=SUCCESS)
        messagebox.showinfo(
            "Aktuell", f"Du hast bereits die neueste Version ({aktuell}).")
        return

    if messagebox.askyesno(
            "Update verfügbar",
            f"Neue Version verfügbar: {neueste}\n"
            f"Installiert: {aktuell or 'unbekannt'}\n\n"
            "Jetzt aktualisieren?\n(nach dem Update das Programm neu starten)"):
        update_starten(neueste)
    else:
        status_label.config(text="Update abgebrochen", fg=SUBTEXT)


def update_starten(ziel):
    """Schritt 3: Update anstoßen und Ziel für die Prüfung nach dem Neustart merken."""
    global installation_laeuft
    update_geplant_merken(installierte_version(), ziel)
    installation_laeuft = True
    status_label.config(text="Installiere Update … (kann einige Minuten dauern)", fg=SUBTEXT)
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
        status_label.config(text=f"✓ Update auf Version {aktuell} erfolgreich", fg=SUCCESS)
        messagebox.showinfo(
            "Update erfolgreich",
            f"Das Update wurde installiert.\nAktuelle Version: {aktuell}")
    elif ziel:
        status_label.config(text="⚠ Update nicht übernommen", fg=ERROR)
        messagebox.showwarning(
            "Update nicht übernommen",
            f"Das Update auf Version {ziel} ist nicht aktiv.\n"
            f"Installiert: {aktuell or 'unbekannt'}.\n\n"
            "Bitte erneut „Auf Updates prüfen“ oder das Programm vollständig neu starten.")
    else:
        # Update versucht, aber kein Ziel bekannt und keine Änderung erkennbar.
        status_label.config(
            text=f"Keine neuere Version installiert (Version {aktuell or 'unbekannt'})",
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
    status_label.config(text=f"Konvertiere Datei {nummer} von {gesamt} …", fg=SUBTEXT)


def konvertierung_fertig(gesamt, fehler):
    global konvertierung_laeuft
    konvertierung_laeuft = False
    ok = gesamt - len(fehler)
    if not fehler:
        status_label.config(text=f"✓ {ok} von {gesamt} Datei(en) konvertiert", fg=SUCCESS)
    else:
        status_label.config(text=f"{ok} von {gesamt} konvertiert – {len(fehler)} Fehler",
                            fg=ERROR)
        meldung = "\n".join(fehler[:10])
        if len(fehler) > 10:
            meldung += f"\n… und {len(fehler) - 10} weitere"
        messagebox.showwarning("Fehler bei einigen Dateien", meldung)


def datei_waehlen(event=None):
    global konvertierung_laeuft
    if installation_laeuft or konvertierung_laeuft:
        return
    if MarkItDown is None:
        installation_anbieten()
        return

    pfade = filedialog.askopenfilenames(title="Dateien auswählen (Mehrfachauswahl möglich)")
    if not pfade:
        return
    if len(pfade) > MAX_DATEIEN:
        messagebox.showwarning(
            "Zu viele Dateien",
            f"Bitte höchstens {MAX_DATEIEN} Dateien auf einmal auswählen.\n"
            f"Du hast {len(pfade)} ausgewählt.")
        return

    if len(pfade) == 1:
        name = os.path.splitext(os.path.basename(pfade[0]))[0]
        ziel = filedialog.asksaveasfilename(
            title="Markdown speichern als",
            defaultextension=".md",
            initialfile=f"{name}.md",
        )
        if not ziel:
            status_label.config(text="Speichern abgebrochen", fg=SUBTEXT)
            return
        argumente = {"ziel_datei": ziel}
    else:
        ordner = filedialog.askdirectory(title="Zielordner für die Markdown-Dateien")
        if not ordner:
            status_label.config(text="Speichern abgebrochen", fg=SUBTEXT)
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
tk.Label(root, text="Dokumente in Markdown umwandeln",
         font=(FONT, 13), bg=BG, fg=SUBTEXT).pack()

# Datei-Karte
card = tk.Frame(root, bg=CARD)
card.pack(fill="x", padx=32, pady=(24, 0), ipady=18)

datei_label = tk.Label(card, text="Noch keine Dateien ausgewählt",
                       font=(FONT, 13), bg=CARD, fg=SUBTEXT)
datei_label.pack(pady=(14, 8))

# Unterstützte Formate (Quelle: github.com/microsoft/markitdown)
formate = [
    ("Dokumente", "PDF · Word · PowerPoint · Excel · Outlook (.msg)"),
    ("Web & Daten", "HTML · CSV · JSON · XML"),
    ("Medien", "Bilder (mit OCR) · Audio (WAV, MP3)"),
    ("Sonstiges", "EPUB · ZIP-Archive · Textdateien"),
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
btn = tk.Label(root, text="Dateien auswählen & konvertieren",
               font=(FONT, 14, "bold"), bg=ACCENT, fg="white",
               padx=24, pady=12)
btn.pack(pady=24)
try:
    btn.config(cursor="pointinghand")  # macOS
except tk.TclError:
    btn.config(cursor="hand2")  # Windows / Linux
btn.bind("<Button-1>", datei_waehlen)
btn.bind("<Enter>", lambda e: btn.config(bg=ACCENT_HOVER))
btn.bind("<Leave>", lambda e: btn.config(bg=ACCENT))

# Update-Link (dezent unter dem Button)
update_link = tk.Label(root, text="Auf Updates prüfen",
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
status_label = tk.Label(root, text="Bereit", font=(FONT, 12),
                        bg=BG, fg=SUBTEXT, wraplength=420)
status_label.pack(side="bottom", pady=(12, 16))

if MarkItDown is None:
    status_label.config(
        text="markitdown ist nicht installiert – Klick auf den Button startet die Installation",
        fg=ERROR)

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
