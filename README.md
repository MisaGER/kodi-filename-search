# Filename Search (Dateisuche) for Kodi

Find videos on your network shares by **keywords in the file name** – no scraper, no library.

![icon](plugin.video.dateisuche/resources/icon.png)

*Deutsche Anleitung weiter unten.*

## Features
- **Update index …** reads the video sources you choose (SMB, NFS, local, … – everything Kodi can browse).
  Indexing only happens when you start it, never automatically.
- **Search …** finds every video whose file name contains **all** keywords (case-insensitive).
  The name of the folder that directly contains the file is searched too – unless it is only a
  number/date, shorter than 3 letters or generic (`Season 1`, `CD2`, `Extras`, `Videos`, …).
  Results found via the folder are shown as `Folder › File`.
- For every new search you can **select the sources** to search; the last choice is remembered.
- Video sources added in Kodi later are pointed out in the main menu and preselected in "Update index".
- **Usage info** in the main menu explains how the add-on works.
- A search can be saved in the main menu (option at the top of the source selection, off by default); context menu **Open folder** jumps to the file's folder.
- The index is stored locally on the device (roughly 70 bytes per video). Nothing is sent anywhere.

Requires **Kodi 20 (Nexus) or newer**. Tested with Kodi 21 (Omega) on Android TV.

## Installation
1. Kodi → *Settings → System → Add-ons* → enable **Unknown sources**.
2. Download [`repository.filenamesearch-1.0.0.zip`](https://MisaGER.github.io/kodi-filename-search/repository.filenamesearch-1.0.0.zip)
   – or in Kodi: *Settings → File manager → Add source* → `https://MisaGER.github.io/kodi-filename-search/`.
3. *Add-ons → Install from zip file* → choose the repository zip.
4. *Add-ons → Install from repository → Filename Search Repository → Video add-ons → Filename Search*.

Updates are then installed automatically by Kodi.

---

## Deutsch

Videos auf Netzwerkfreigaben **nach Stichwörtern im Dateinamen** finden – ohne Scraper, ohne Bibliothek.

### Funktionen
- **Index aktualisieren …** liest die gewählten Video-Quellen ein (SMB, NFS, lokal, … – alles, was Kodi lesen kann).
  Eingelesen wird nur auf Wunsch, nie automatisch.
- **Suchen …** findet alle Videos, deren Dateiname **alle** Stichwörter enthält (Groß-/Kleinschreibung egal).
  Der Name des Ordners, in dem die Datei liegt, wird mitdurchsucht – außer er besteht nur aus Zahlen/Datum,
  hat weniger als 3 Buchstaben oder ist allgemein (`Staffel 1`, `CD2`, `Extras`, `Videos`, …).
  Treffer über den Ordner erscheinen als `Ordner › Datei`.
- Bei jeder neuen Suche lassen sich die **Freigaben an- und abwählen**, die letzte Auswahl wird gemerkt.
- Später in Kodi hinzugefügte Video-Quellen werden im Hauptmenü gemeldet und bei „Index aktualisieren“ vorausgewählt.
- **Bedienungshinweise** im Hauptmenü erklären die Arbeitsweise des Add-ons.
- Eine Suche lässt sich im Hauptmenü speichern (Option oben in der Freigabe-Auswahl, standardmäßig aus); Kontextmenü **Ordner öffnen** springt zum Ordner der Datei.
- Der Index liegt nur lokal auf dem Gerät (ca. 70 Byte pro Video). Es werden keine Daten übertragen.

Benötigt **Kodi 20 (Nexus) oder neuer**. Getestet mit Kodi 21 (Omega) unter Android TV.

### Installation
1. Kodi → *Einstellungen → System → Add-ons* → **Unbekannte Quellen** erlauben.
2. [`repository.filenamesearch-1.0.0.zip`](https://MisaGER.github.io/kodi-filename-search/repository.filenamesearch-1.0.0.zip) herunterladen
   – oder in Kodi: *Einstellungen → Dateimanager → Quelle hinzufügen* → `https://MisaGER.github.io/kodi-filename-search/`.
3. *Add-ons → Aus ZIP-Datei installieren* → Repository-ZIP wählen.
4. *Add-ons → Aus Repository installieren → Filename Search Repository → Video-Add-ons → Filename Search*.

Updates installiert Kodi danach automatisch.

---

## For maintainers / Für die Pflege
```
python3 tools/make_icon.py     # icon (only when changed)
python3 tools/build.py         # applies config.json, regenerates strings.po, builds docs/
```
- Texts: `tools/strings.py` (English + German in one table).
- New version: raise `version` in `plugin.video.dateisuche/addon.xml`, add a line to `<news>`, run `build.py`, commit, push.
- GitHub Pages: *Settings → Pages → Deploy from branch → `main` / `docs`*.

License: MIT
