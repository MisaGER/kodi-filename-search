#!/usr/bin/env python3
"""Single source of all UI texts. Run to (re)generate the Kodi strings.po files.

    python3 tools/strings.py
"""
import os

ADDON_ID = "plugin.video.dateisuche"

# id: (English, German)
STRINGS = {
    30000: ("Search …", "Suchen …"),
    30001: ("Enter one or more keywords. All of them must appear in the file name or in the name of the folder "
            "containing the file (folders with numbers, short or generic names are ignored).",
            "Ein oder mehrere Stichwörter eingeben. Alle müssen im Dateinamen oder im Namen des Ordners vorkommen, "
            "in dem die Datei liegt (Ordner mit Zahlen, kurzen oder allgemeinen Namen werden ignoriert)."),
    30002: ("Search: %s", "Suche: %s"),
    30003: ("Remove from list", "Aus der Liste entfernen"),
    30004: ("Index: %d videos from %d source(s), as of %s", "Index: %d Videos aus %d Freigabe(n), Stand %s"),
    30005: ("No index yet – please run \"Update index\" first", "Noch kein Index – bitte zuerst „Index aktualisieren“"),
    30006: ("Update index …", "Index aktualisieren …"),
    30007: ("Re-read the selected sources. Depending on their size this takes a few minutes.",
            "Gewählte Freigaben neu einlesen. Das dauert je nach Größe einige Minuten."),
    30008: ("There is no index yet.[CR]Please choose \"Update index\" first.",
            "Es gibt noch keinen Index.[CR]Bitte zuerst „Index aktualisieren“ wählen."),
    30009: ("Filename search – keywords", "Dateisuche – Stichwörter"),
    30010: ("Search in which sources?", "In welchen Freigaben suchen?"),
    30011: ("%d videos", "%d Videos"),
    30012: ("No source selected", "Keine Freigabe ausgewählt"),
    30013: ("%d results – only the first %d are shown", "%d Treffer – nur die ersten %d werden angezeigt"),
    30014: ("No results for \"%s\"", "Keine Treffer für „%s“"),
    30015: ("Open folder", "Ordner öffnen"),
    30016: ("%s: %d videos (as of %s)", "%s: %d Videos (Stand %s)"),
    30017: ("Delete index of this source", "Index dieser Freigabe löschen"),
    30018: ("No index available", "Noch kein Index vorhanden"),
    30019: ("No video sources are set up in Kodi.", "In Kodi sind keine Video-Quellen eingerichtet."),
    30020: ("Which sources should be indexed?", "Welche Freigaben einlesen?"),
    30021: ("Reading sources …", "Freigaben werden eingelesen …"),
    30022: ("Source %d of %d: %s", "Freigabe %d von %d: %s"),
    30023: ("%d folders, %d videos", "%d Ordner, %d Videos"),
    30024: ("%d videos indexed in %d:%02d min.", "%d Videos eingelesen in %d:%02d Min."),
    30025: ("%d folders could not be read.", "%d Ordner waren nicht lesbar."),
    30026: ("Cancelled. Sources already finished have been saved.",
            "Abgebrochen. Bereits fertige Freigaben wurden gespeichert."),
    30027: ("Delete the index of this source?", "Index dieser Freigabe löschen?"),
    30028: ("in %s", "in %s"),
    30029: ("%d new source(s) not indexed yet – update index …",
            "%d neue Freigabe(n) noch nicht im Index – Index aktualisieren …"),
    30030: ("Added in Kodi since the last index update: %s", "Seit dem letzten Einlesen in Kodi hinzugekommen: %s"),
    30031: ("no longer in Kodi", "nicht mehr in Kodi"),
    30032: ("new", "neu"),
}

HEADER = '''# Kodi Media Center language file
# Addon id: {addon}
msgid ""
msgstr ""
"Project-Id-Version: {addon}\\n"
"MIME-Version: 1.0\\n"
"Content-Type: text/plain; charset=UTF-8\\n"
"Content-Transfer-Encoding: 8bit\\n"
"Language: {lang}\\n"
"Plural-Forms: nplurals=2; plural=(n != 1);\\n"

'''


def esc(text):
    return text.replace("\\", "\\\\").replace('"', '\\"')


def write(lang_dir, lang, german):
    root = os.path.join(os.path.dirname(__file__), "..", ADDON_ID, "resources", "language", lang_dir)
    os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, "strings.po"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(HEADER.format(addon=ADDON_ID, lang=lang))
        for sid, (en, de) in sorted(STRINGS.items()):
            fh.write('msgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n\n' % (sid, esc(en), esc(de) if german else ""))


if __name__ == "__main__":
    write("resource.language.en_gb", "en", german=False)
    write("resource.language.de_de", "de", german=True)
    print("strings.po written (%d strings)" % len(STRINGS))
