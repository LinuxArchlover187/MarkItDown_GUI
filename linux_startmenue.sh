#!/bin/sh
# Legt einen Startmenü-Eintrag für MarkItDown GUI an (nur Linux).
# Der Eintrag verweist auf den aktuellen Speicherort von MarkItDown.py.
# Nach dem Verschieben des Ordners einfach erneut ausführen.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
PY="$(command -v python3)" || { echo "python3 nicht gefunden." >&2; exit 1; }
ZIEL="${XDG_DATA_HOME:-$HOME/.local/share}/applications/markitdown-gui.desktop"
mkdir -p "$(dirname "$ZIEL")"
cat > "$ZIEL" <<EOF
[Desktop Entry]
Type=Application
Name=MarkItDown GUI
Comment=Dokumente in Markdown umwandeln
Exec="$PY" "$DIR/MarkItDown.py"
Terminal=false
Categories=Utility;
EOF
echo "Startmenü-Eintrag angelegt: $ZIEL"
