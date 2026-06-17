# MarkItDown GUI

Eine einfache macOS-Oberfläche (Tkinter), um Dateien mit dem Python-Paket
[`markitdown`](https://github.com/microsoft/markitdown) in Markdown umzuwandeln.

## Funktionen

- Dateien per Dialog auswählen und in Markdown konvertieren (bis zu 20 pro Durchgang)
- Dunkles Theme mit Violett-Akzent
- Installiert `markitdown[all]` bei Bedarf direkt aus der Oberfläche
- Prüft auf kompatible Updates innerhalb der Versionsspanne `>=0.1,<0.2`
- Als signierte `MarkItDown.app` für macOS verpackt

## Verwendung

Direkt als Skript:

```sh
python3 MarkItDown.py
```

Oder die mitgelieferte App `MarkItDown.app` per Doppelklick starten.

## Entwicklung

Nach Änderungen an `MarkItDown.py` die App neu bauen und signieren:

```sh
./app_aktualisieren.sh
```

Das Skript kopiert `MarkItDown.py` nach `MarkItDown.app/Contents/Resources/Gui.py`
und signiert die App neu.

## Voraussetzungen

- macOS mit Python 3
- `markitdown[all]` (kann über die Oberfläche installiert werden)
