#!/bin/zsh
# Kopiert das GUI-Skript in die App und signiert sie neu.
# Nach jeder Änderung an MarkItDown.py einmal ausführen: ./app_aktualisieren.sh
set -e
DIR="${0:A:h}"
cp "$DIR/MarkItDown.py" "$DIR/MarkItDown.app/Contents/Resources/Gui.py"
xattr -cr "$DIR/MarkItDown.app"
codesign --force --deep --sign - "$DIR/MarkItDown.app"
echo "MarkItDown.app aktualisiert und signiert."
