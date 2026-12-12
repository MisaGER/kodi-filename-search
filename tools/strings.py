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
    30033: ("Usage info", "Bedienungshinweise"),
    30034: ("How the add-on works", "So arbeitet das Add-on"),
    30035: ('[B]What it does[/B][CR]Filename Search finds videos by keywords in their file name or folder name. It does not use Kodi\'s library or scrapers, so it also finds files that were never scraped.[CR][CR][B]1. Update index[/B][CR]Choose which of Kodi\'s video sources to read. The add-on goes through all their folders and stores the paths of all video files in a local index on this device. This only happens when you start it, never automatically. Run it again after files were added, renamed or removed. Large sources take a few minutes.[CR][CR][B]2. Search[/B][CR]Enter one or more keywords. Only the local index is searched, so results appear at once.[CR]• Every keyword must appear, in any order, upper or lower case, also as part of a word: "ring lord" finds "The.Lord.of.the.Rings.mkv".[CR]• Spaces separate keywords; there is no search for an exact phrase.[CR]• The file name and the name of the folder directly containing the file are searched. Folder names that say nothing about the content are ignored: numbers and dates, names with fewer than 3 letters, "Season 1", "CD2", "Part 3", "Extras", "Videos" and similar.[CR]• At most 3000 results are shown.[CR][CR][B]Choosing sources[/B][CR]• For every search you choose which indexed sources to search. Your last choice is remembered; sources indexed later are selected automatically.[CR]• Video sources added in Kodi after the last index update are shown in yellow in the main menu and preselected (marked "new") in "Update index". If you deselect one there, it is no longer reported as new.[CR]• Sources removed from Kodi are marked "no longer in Kodi". Delete their index in the index overview with the context menu.[CR][CR][B]Results and saved searches[/B][CR]• Select a result to play it. The context menu entry "Open folder" opens the folder containing the file.[CR]• A search is only added to the main menu if you tick \"Save this search in the main menu\" at the top of the source selection (off by default). The main menu keeps up to 15 saved searches together with the sources searched. Remove one with the context menu.[CR][CR][B]What is indexed[/B][CR]• Only file types Kodi plays as video. Playlists, archives, .strm, .nfo and text files are skipped, as well as hidden folders and NAS system folders such as @eaDir or #recycle.[CR]• Only normal sources (SMB, NFS, local folders and the like). Multi-folder sources, plugin and special:// sources are not supported.[CR][CR][B]Privacy[/B][CR]The index is stored only on this device, in the add-on\'s data folder. Nothing is sent anywhere. The add-on never shows user names or passwords contained in source paths.',
            '[B]Was das Add-on macht[/B][CR]Die Dateisuche findet Videos über Stichwörter im Datei- oder Ordnernamen. Sie nutzt weder Kodis Bibliothek noch Scraper und findet deshalb auch Dateien, die nie gescrapt wurden.[CR][CR][B]1. Index aktualisieren[/B][CR]Wähle, welche Video-Quellen von Kodi eingelesen werden. Das Add-on geht durch alle Ordner und speichert die Pfade aller Videodateien in einem lokalen Index auf diesem Gerät. Das passiert nur, wenn du es startest, nie automatisch. Nach dem Hinzufügen, Umbenennen oder Löschen von Dateien erneut ausführen. Große Freigaben brauchen einige Minuten.[CR][CR][B]2. Suchen[/B][CR]Ein oder mehrere Stichwörter eingeben. Durchsucht wird nur der lokale Index, die Treffer erscheinen deshalb sofort.[CR]• Jedes Stichwort muss vorkommen, in beliebiger Reihenfolge, ohne Rücksicht auf Groß- und Kleinschreibung, auch als Teil eines Wortes: „ring herr“ findet „Der.Herr.der.Ringe.mkv“.[CR]• Leerzeichen trennen Stichwörter; nach einem genauen Ausdruck wird nicht gesucht.[CR]• Durchsucht werden der Dateiname und der Name des Ordners, in dem die Datei direkt liegt. Ordnernamen ohne Aussage über den Inhalt werden ignoriert: Zahlen und Datumsangaben, Namen mit weniger als 3 Buchstaben, „Staffel 1“, „CD2“, „Teil 3“, „Extras“, „Videos“ und Ähnliches.[CR]• Es werden höchstens 3000 Treffer angezeigt.[CR][CR][B]Freigaben auswählen[/B][CR]• Bei jeder Suche wählst du, welche Freigaben aus dem Index durchsucht werden. Die letzte Auswahl wird gemerkt; später eingelesene Freigaben sind automatisch ausgewählt.[CR]• Video-Quellen, die nach dem letzten Einlesen in Kodi hinzugekommen sind, erscheinen gelb im Hauptmenü und sind bei „Index aktualisieren“ vorausgewählt (markiert mit „neu“). Wählst du eine dort ab, wird sie nicht mehr als neu gemeldet.[CR]• In Kodi entfernte Quellen sind mit „nicht mehr in Kodi“ markiert. Ihren Index löschst du in der Index-Übersicht über das Kontextmenü.[CR][CR][B]Treffer und gespeicherte Suchen[/B][CR]• Einen Treffer auswählen, um ihn abzuspielen. Der Kontextmenü-Eintrag „Ordner öffnen“ öffnet den Ordner, in dem die Datei liegt.[CR]• Eine Suche kommt nur ins Hauptmenü, wenn du oben in der Freigabe-Auswahl „Diese Suche im Hauptmenü speichern“ anhakst (standardmäßig aus). Das Hauptmenü behält bis zu 15 gespeicherte Suchen, zusammen mit den durchsuchten Freigaben. Entfernen über das Kontextmenü.[CR][CR][B]Was eingelesen wird[/B][CR]• Nur Dateitypen, die Kodi als Video abspielt. Playlisten, Archive, .strm-, .nfo- und Textdateien werden übersprungen, ebenso versteckte Ordner und NAS-Systemordner wie @eaDir oder #recycle.[CR]• Nur normale Quellen (SMB, NFS, lokale Ordner und Ähnliches). Quellen aus mehreren Ordnern, Plugin- und special://-Quellen werden nicht unterstützt.[CR][CR][B]Datenschutz[/B][CR]Der Index wird nur auf diesem Gerät gespeichert, im Datenordner des Add-ons. Es werden keine Daten übertragen. Benutzernamen und Passwörter in Quellpfaden zeigt das Add-on nie an.'),
    30036: ("Save this search in the main menu", "Diese Suche im Hauptmenü speichern"),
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
