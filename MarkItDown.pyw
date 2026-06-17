"""Windows-Starter ohne Konsolenfenster.

Ein Doppelklick auf diese Datei startet die GUI über ``pythonw`` (durch die
``.pyw``-Endung), sodass kein schwarzes Terminalfenster erscheint. Die eigentliche
Anwendung steht in ``MarkItDown.py`` – diese Datei führt sie nur aus, damit es
weiterhin nur eine Code-Quelle gibt (wichtig für den macOS-App-Build).
"""
import os
import runpy

runpy.run_path(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "MarkItDown.py"),
    run_name="__main__",
)
