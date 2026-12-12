# -*- coding: utf-8 -*-
"""Filename Search (Dateisuche): find videos by keywords in their file or folder name.

* "Update index" reads the selected video sources from sources.xml recursively (on demand only)
  and stores one text file per source with the relative paths.
* "Search" only reads this local index: every keyword must appear in the file name or in the
  name of the folder that directly contains the file (if that folder name is meaningful).
"""
import hashlib
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from urllib.parse import parse_qsl, urlencode

import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin
import xbmcvfs

ADDON = xbmcaddon.Addon()
TITLE = ADDON.getAddonInfo("name")
URL = sys.argv[0]
HANDLE = int(sys.argv[1]) if len(sys.argv) > 1 else -1
ARGS = dict(parse_qsl(sys.argv[2][1:])) if len(sys.argv) > 2 else {}

DATA = xbmcvfs.translatePath(ADDON.getAddonInfo("profile"))
INDEX_DIR = os.path.join(DATA, "index")
RECENT_FILE = os.path.join(DATA, "letzte_suchen.json")   # file name kept for existing installations
SELECTION_FILE = os.path.join(DATA, "auswahl.json")      # sources deselected in the last search
KNOWN_FILE = os.path.join(DATA, "bekannte_quellen.json")  # sources offered in the last index dialog

MAX_RESULTS = 3000
MAX_RECENT = 15
# NAS / Windows system folders and recycle bins
SKIP_DIRS = {"@eadir", "#recycle", "#snapshot", "@recycle", "$recycle.bin", ".@__thumb",
             "lost+found", "system volume information", "@tmp"}
# Listed by Kodi as "video", but not videos
NOT_VIDEO = (".zip", ".rar", ".001", ".m3u", ".m3u8", ".pls", ".xsp", ".cue", ".strm",
             ".wpl", ".b4s", ".nfo", ".txt", ".xml")
# Folder names that say nothing about the content (additionally: fewer than 3 letters)
FOLDER_NUMBERED = re.compile(
    r"(staffel|season|serie|s|disc|disk|cd|dvd|teil|part|pt|vol|volume|folge|episode|ep|band|tag|day|woche|week)"
    r"[\s._-]*\d+", re.IGNORECASE)
FOLDER_GENERIC = {"video", "videos", "film", "filme", "movie", "movies", "sample", "samples", "extra", "extras",
                  "download", "downloads", "neuer ordner", "new folder", "temp", "tmp", "misc", "sonstiges",
                  "diverses", "neu", "new", "alt", "old", "archiv", "archive", "sonstige", "unsortiert", "unsorted"}
MIN_LETTERS = 3

VIDEO_EXT = tuple(e.lower() for e in xbmc.getSupportedMedia("video").split("|")
                  if e and e.lower() not in NOT_VIDEO)


def L(string_id):
    return ADDON.getLocalizedString(string_id)


def url(**kw):
    return URL + "?" + urlencode(kw)


def masked(path):
    """Never show credentials contained in a path."""
    return re.sub(r"://[^@/]*@", "://", path)


def with_slash(path):
    return path if path.endswith("/") else path + "/"


def time_text(ts):
    return time.strftime(xbmc.getRegion("dateshort") + " %H:%M", time.localtime(ts))


# ---------------------------------------------------------------- sources and index

def video_sources():
    """Video sources from sources.xml: list of (name, path); None if sources.xml cannot be read."""
    try:
        root = ET.parse(xbmcvfs.translatePath("special://profile/sources.xml")).getroot()
    except Exception:
        return None
    video = root.find("video")
    result = []
    if video is None:
        return result
    for source in video.findall("source"):
        name = (source.findtext("name") or "").strip()
        for p in source.findall("path"):
            path = (p.text or "").strip()
            if path and not path.startswith(("multipath://", "addons://", "plugin://", "special://")):
                result.append((name or path, with_slash(path)))
    return result


def key(path):
    return hashlib.md5(path.encode("utf-8")).hexdigest()


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return default


def save_json(path, data):
    os.makedirs(DATA, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)


def new_sources(sources, metas):
    """Video sources that are not indexed and were not yet offered in the index dialog."""
    indexed = {m["pfad"] for m in metas}
    known = set(load_json(KNOWN_FILE, []))
    return [(n, p) for n, p in sources or [] if p not in indexed and p not in known]


def is_orphan(meta, sources):
    """Indexed source that no longer exists in Kodi (only if sources.xml could be read)."""
    return sources is not None and meta["pfad"] not in {p for _, p in sources}


def index_metas():
    """All stored index entries (metadata), sorted by name."""
    metas = []
    if not os.path.isdir(INDEX_DIR):
        return metas
    for name in os.listdir(INDEX_DIR):
        if name.endswith(".json"):
            try:
                with open(os.path.join(INDEX_DIR, name), encoding="utf-8") as fh:
                    metas.append(json.load(fh))
            except Exception:
                pass
    return sorted(metas, key=lambda m: m.get("name", "").casefold())


def is_video(name):
    n = name.lower()
    return n.endswith(VIDEO_EXT) and not n.endswith(NOT_VIDEO)


def read_source(base, dialog, percent, head):
    """Reads one source recursively. Returns (list of relative paths or None if cancelled, error count)."""
    stack = [base]
    files_found = []
    folders = 0
    errors = 0
    while stack:
        if dialog.iscanceled():
            return None, errors
        folder = stack.pop()
        try:
            dirs, files = xbmcvfs.listdir(folder)
        except Exception:
            errors += 1
            continue
        for d in dirs:
            if d.startswith(".") or d.lower() in SKIP_DIRS:
                continue
            stack.append(folder + d + "/")
        rel = folder[len(base):]
        for f in files:
            if not f.startswith(".") and is_video(f):
                files_found.append(rel + f)
        folders += 1
        if folders % 10 == 0:
            dialog.update(percent, "%s\n%s\n%s" % (head, L(30023) % (folders, len(files_found)), rel or "/"))
    return files_found, errors


def save_index(name, path, files):
    os.makedirs(INDEX_DIR, exist_ok=True)
    k = key(path)
    with open(os.path.join(INDEX_DIR, k + ".txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(f.replace("\n", " ") for f in files))
    meta = {"name": name, "pfad": path, "zeit": time.time(), "anzahl": len(files)}
    with open(os.path.join(INDEX_DIR, k + ".json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False)


def delete_index(path):
    k = key(path)
    for ext in (".txt", ".json"):
        try:
            os.remove(os.path.join(INDEX_DIR, k + ext))
        except OSError:
            pass


def folder_counts(name):
    """Is the folder name meaningful enough to be searched?"""
    n = name.strip()
    if sum(ch.isalpha() for ch in n) < MIN_LETTERS:       # numbers, dates, too short
        return False
    if FOLDER_NUMBERED.fullmatch(n):                       # Season 1, CD2, Part 3 ...
        return False
    return n.casefold() not in FOLDER_GENERIC


def search(text, selection=None):
    """Every keyword must appear in the file name or in the (meaningful) name of the folder directly
    containing the file. selection: set of index keys or None (= all sources).
    Returns [(label, full path, source name)]; label is "Folder › File" if the folder contributed."""
    words = [w.casefold() for w in text.split() if w.strip()]
    hits = []
    if not words:
        return hits
    folder_cache = {}
    for meta in index_metas():
        if selection is not None and key(meta["pfad"]) not in selection:
            continue
        try:
            with open(os.path.join(INDEX_DIR, key(meta["pfad"]) + ".txt"), encoding="utf-8") as fh:
                for line in fh:
                    rel = line.rstrip("\n")
                    parts = rel.rsplit("/", 2)
                    name = parts[-1]
                    low = name.casefold()
                    if all(w in low for w in words):
                        hits.append((name, meta["pfad"] + rel, meta["name"]))
                        continue
                    if len(parts) < 2:                     # file lies directly in the source
                        continue
                    folder = parts[-2]
                    ok = folder_cache.get(folder)
                    if ok is None:
                        ok = folder_cache[folder] = folder_counts(folder)
                    if ok:
                        combined = folder.casefold() + "/" + low
                        if all(w in combined for w in words):
                            hits.append(("%s › %s" % (folder, name), meta["pfad"] + rel, meta["name"]))
        except OSError:
            continue
    hits.sort(key=lambda t: t[0].casefold())
    return hits


# ---------------------------------------------------------------- recent searches

def recent_load():
    try:
        with open(RECENT_FILE, encoding="utf-8") as fh:
            items = json.load(fh)
    except Exception:
        return []
    return [{"q": x, "f": ""} if isinstance(x, str) else x for x in items]


def recent_save(items):
    os.makedirs(DATA, exist_ok=True)
    with open(RECENT_FILE, "w", encoding="utf-8") as fh:
        json.dump(items[:MAX_RECENT], fh, ensure_ascii=False)


def remember(q, f):
    items = [x for x in recent_load() if not (x["q"].casefold() == q.casefold() and x["f"] == f)]
    recent_save([{"q": q, "f": f}] + items)


def selection_from(f):
    """'' = all sources, otherwise comma separated index keys."""
    return set(f.split(",")) if f else None


def selection_text(f):
    if not f:
        return ""
    names = [m["name"] for m in index_metas() if key(m["pfad"]) in selection_from(f)]
    return " [COLOR grey](%s)[/COLOR]" % (L(30028) % ", ".join(names)) if names else ""


# ---------------------------------------------------------------- views / actions

def entry(label, target, plot="", context=None, action=False):
    """action=True: not a folder but a command (Kodi then runs the plugin as a script)."""
    li = xbmcgui.ListItem(label=label, offscreen=True)
    if plot:
        li.getVideoInfoTag().setPlot(plot)
    if context:
        li.addContextMenuItems(context)
    if action:
        li.setProperty("IsPlayable", "false")
    xbmcplugin.addDirectoryItem(HANDLE, target, li, isFolder=not action)


def main_menu():
    metas = index_metas()
    fresh = new_sources(video_sources(), metas)
    entry("[B]%s[/B]" % L(30000), url(aktion="suche"), L(30001), action=True)
    if fresh:
        entry("[COLOR yellow]%s[/COLOR]" % (L(30029) % len(fresh)), url(aktion="index"),
              L(30030) % ", ".join(n for n, _ in fresh), action=True)
    for e in recent_load():
        entry((L(30002) % e["q"]) + selection_text(e["f"]), url(aktion="treffer", q=e["q"], f=e["f"]),
              context=[(L(30003), "RunPlugin(%s)" % url(aktion="vergessen", q=e["q"], f=e["f"]))])
    if metas:
        total = sum(m.get("anzahl", 0) for m in metas)
        oldest = min(m.get("zeit", 0) for m in metas)
        label = "[I]%s[/I]" % (L(30004) % (total, len(metas), time_text(oldest)))
    else:
        label = "[I]%s[/I]" % L(30005)
    entry(label, url(aktion="status"))
    entry(L(30006), url(aktion="index"), L(30007), action=True)
    entry(L(30033), url(aktion="info"), L(30034), action=True)
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)


def no_listing():
    """Called as a folder (e.g. from an old view): end the empty listing cleanly."""
    if HANDLE >= 0:
        xbmcplugin.endOfDirectory(HANDLE, succeeded=False)


def action_search():
    no_listing()
    metas = index_metas()
    if not metas:
        xbmcgui.Dialog().ok(TITLE, L(30008))
        return
    kb = xbmc.Keyboard("", L(30009))
    kb.doModal()
    if not (kb.isConfirmed() and kb.getText().strip()):
        return
    q = " ".join(kb.getText().split())
    f = ""
    sources = video_sources()
    # First entry is the option "save this search in the main menu" (off by default), then the sources
    options = ["[I]%s[/I]" % L(30036)] + ["%s  [COLOR grey](%s%s)[/COLOR]" % (
        m["name"], L(30011) % m.get("anzahl", 0), (", " + L(30031)) if is_orphan(m, sources) else "")
        for m in metas]
    # The last choice is stored as the deselected sources, so newly indexed sources start selected
    excluded = set(load_json(SELECTION_FILE, []))
    preselect = [i + 1 for i, m in enumerate(metas) if key(m["pfad"]) not in excluded]
    answer = xbmcgui.Dialog().multiselect(L(30010), options, preselect=preselect)
    if answer is None:                # cancelled
        return
    save = 0 in answer
    chosen = [i - 1 for i in answer if i > 0]
    if not chosen:
        xbmcgui.Dialog().notification(TITLE, L(30012), xbmcgui.NOTIFICATION_INFO, 3000)
        return
    save_json(SELECTION_FILE, sorted(key(m["pfad"]) for i, m in enumerate(metas) if i not in chosen))
    if len(chosen) < len(metas):
        f = ",".join(key(metas[i]["pfad"]) for i in chosen)
    if save:
        remember(q, f)
    xbmc.executebuiltin("Container.Update(%s)" % url(aktion="treffer", q=q, f=f))


def action_results(q, f=""):
    hits = search(q, selection_from(f))
    xbmcplugin.setPluginCategory(HANDLE, L(30002) % q)
    xbmcplugin.setContent(HANDLE, "videos")
    if len(hits) > MAX_RESULTS:
        xbmcgui.Dialog().notification(TITLE, L(30013) % (len(hits), MAX_RESULTS), xbmcgui.NOTIFICATION_INFO, 5000)
    elif not hits:
        xbmcgui.Dialog().notification(TITLE, L(30014) % q, xbmcgui.NOTIFICATION_INFO, 4000)
    items = []
    for label, full, source in hits[:MAX_RESULTS]:
        folder = full.rsplit("/", 1)[0] + "/"
        li = xbmcgui.ListItem(label=label, label2=source, offscreen=True)
        tag = li.getVideoInfoTag()
        tag.setTitle(label)
        tag.setMediaType("video")
        tag.setPlot("%s\n\n%s" % (source, masked(folder)))
        li.addContextMenuItems([(L(30015), 'ActivateWindow(Videos,"%s",return)' % folder)])
        items.append((full, li, False))
    xbmcplugin.addDirectoryItems(HANDLE, items, len(items))
    xbmcplugin.addSortMethod(HANDLE, xbmcplugin.SORT_METHOD_LABEL_IGNORE_THE)
    xbmcplugin.addSortMethod(HANDLE, xbmcplugin.SORT_METHOD_FILE)
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)


def action_status():
    metas = index_metas()
    sources = video_sources()
    for m in metas:
        label = L(30016) % (m["name"], m.get("anzahl", 0), time_text(m.get("zeit", 0)))
        if is_orphan(m, sources):
            label += " [COLOR grey](%s)[/COLOR]" % L(30031)
        entry(label,
              url(aktion="status"), masked(m["pfad"]),
              context=[(L(30017), "RunPlugin(%s)" % url(aktion="loeschen", pfad=m["pfad"]))])
    if not metas:
        entry(L(30018), url(aktion="status"))
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)


def action_index():
    no_listing()
    sources = video_sources()
    if not sources:
        xbmcgui.Dialog().ok(TITLE, L(30019))
        return
    # Same order as the source selection when searching: by name, ignoring case
    sources.sort(key=lambda src: (src[0].casefold(), src[1]))
    metas = index_metas()
    existing = {m["pfad"] for m in metas}
    fresh = {p for _, p in new_sources(sources, metas)}
    options = ["%s  [COLOR grey](%s)[/COLOR]%s" % (n, masked(p), ("  [COLOR yellow]%s[/COLOR]" % L(30032)) if p in fresh else "")
               for n, p in sources]
    # Indexed sources and sources added in Kodi since the last time are preselected
    preselect = [i for i, (_, p) in enumerate(sources) if p in existing or p in fresh]
    chosen = xbmcgui.Dialog().multiselect(L(30020), options, preselect=preselect)
    if chosen is not None:
        # Remember what was offered: a new source deselected here is not offered as "new" again
        save_json(KNOWN_FILE, sorted({p for _, p in sources} | set(load_json(KNOWN_FILE, []))))
    if not chosen:
        return
    dialog = xbmcgui.DialogProgress()
    dialog.create(TITLE, L(30021))
    total, errors_total, cancelled = 0, 0, False
    start = time.time()
    for nr, i in enumerate(chosen):
        name, path = sources[i]
        head = L(30022) % (nr + 1, len(chosen), name)
        files, errors = read_source(path, dialog, int(100 * nr / len(chosen)), head)
        if files is None:
            cancelled = True
            break
        save_index(name, path, files)
        total += len(files)
        errors_total += errors
    dialog.close()
    duration = int(time.time() - start)
    text = L(30024) % (total, duration // 60, duration % 60)
    if errors_total:
        text += "[CR]" + L(30025) % errors_total
    if cancelled:
        text = L(30026) + "[CR]" + text
    xbmcgui.Dialog().ok(TITLE, text)
    xbmc.executebuiltin("Container.Refresh")


def main():
    # URL parameters are kept in German so that existing "recent searches" and views keep working
    action = ARGS.get("aktion")
    if action == "suche":
        action_search()
    elif action == "treffer":
        action_results(ARGS.get("q", ""), ARGS.get("f", ""))
    elif action == "index":
        action_index()
    elif action == "info":
        no_listing()
        xbmcgui.Dialog().textviewer("%s – %s" % (TITLE, L(30033)), L(30035))
    elif action == "status":
        action_status()
    elif action == "vergessen":
        recent_save([x for x in recent_load() if not (x["q"] == ARGS.get("q") and x["f"] == ARGS.get("f", ""))])
        xbmc.executebuiltin("Container.Refresh")
    elif action == "loeschen":
        if xbmcgui.Dialog().yesno(TITLE, L(30027)):
            delete_index(ARGS.get("pfad", ""))
            xbmc.executebuiltin("Container.Refresh")
    else:
        main_menu()
