#!/usr/bin/env python3
"""Builds the Kodi repository into docs/.

    python3 tools/build.py            # stable channel (branch main, published via GitHub Pages)
    python3 tools/build.py --beta     # beta channel (branch "beta", read by Kodi via raw.githubusercontent.com)

Both: apply config.json, regenerate strings, zip, write addons.xml(.md5).
Stable docs/ contains the add-on, the stable repository and the (optional) beta repository.
Beta docs/ contains the add-on and the beta repository only.
Kodi takes updates of an add-on only from the repository it was installed from ("origin"), so
installing the beta repository changes nothing until the user picks the beta under "Versions".

Layout of docs/:
    index.html                                     links for Kodi's file manager / browser
    repository.filenamesearch-<ver>.zip            install this once in Kodi
    addons.xml, addons.xml.md5                     read by the repository add-on
    <addon-id>/<addon-id>-<ver>.zip                add-on packages
    <addon-id>/resources/icon.png                  icon shown when browsing the repository
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS = os.path.join(ROOT, "docs")
PLUGIN = "plugin.video.dateisuche"
REPO = "repository.filenamesearch"
BETA_REPO = "repository.filenamesearch.beta"
ADDONS = [PLUGIN, REPO, BETA_REPO]
BETA = "--beta" in sys.argv[1:]
SKIP = {".git", "__pycache__", ".DS_Store"}


def config():
    with open(os.path.join(ROOT, "config.json"), encoding="utf-8") as fh:
        cfg = json.load(fh)
    cfg["base_url"] = "https://%s.github.io/%s/" % (cfg["github_user"], cfg["repo_name"])
    cfg["site"] = "https://github.com/%s/%s" % (cfg["github_user"], cfg["repo_name"])
    cfg["beta_url"] = "https://raw.githubusercontent.com/%s/%s/%s/docs/" % (
        cfg["github_user"], cfg["repo_name"], cfg["beta_branch"])
    return cfg


def apply_config(cfg):
    """Writes provider, website and repository URLs from config.json into all addon.xml files."""
    for addon in ADDONS:
        base = cfg["beta_url"] if addon == BETA_REPO else cfg["base_url"]
        path = os.path.join(ROOT, addon, "addon.xml")
        with open(path, encoding="utf-8") as fh:
            xml = fh.read()
        xml = re.sub(r'provider-name="[^"]*"', 'provider-name="%s"' % cfg["provider"], xml, count=1)
        xml = re.sub(r"<website>[^<]*</website>", "<website>%s</website>" % cfg["site"], xml)
        xml = re.sub(r"<source>[^<]*</source>", "<source>%s</source>" % cfg["site"], xml)
        xml = re.sub(r"(<info[^>]*>)[^<]*(</info>)", r"\g<1>%saddons.xml\2" % base, xml)
        xml = re.sub(r"(<checksum>)[^<]*(</checksum>)", r"\g<1>%saddons.xml.md5\2" % base, xml)
        xml = re.sub(r"(<datadir[^>]*>)[^<]*(</datadir>)", r"\g<1>%s\2" % base, xml)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(xml)


MIT = """MIT License

Copyright (c) 2026 {provider}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def fill_readme(cfg):
    """Replaces the GitHub user placeholder in README.md (only once, while it is still there)."""
    path = os.path.join(ROOT, "README.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if "YOUR-GITHUB-USER" in text and "YOUR-" not in cfg["github_user"]:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text.replace("YOUR-GITHUB-USER", cfg["github_user"]))


def write_licenses(cfg):
    for folder in ["."] + ADDONS:
        with open(os.path.join(ROOT, folder, "LICENSE.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(MIT.format(provider=cfg["provider"]))


def addon_version(addon):
    return ET.parse(os.path.join(ROOT, addon, "addon.xml")).getroot().get("version")


def zip_addon(addon, target):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder, dirs, files in os.walk(os.path.join(ROOT, addon)):
            dirs[:] = sorted(d for d in dirs if d not in SKIP)
            for name in sorted(files):
                if name in SKIP or name.endswith(".pyc"):
                    continue
                full = os.path.join(folder, name)
                zf.write(full, os.path.relpath(full, ROOT))


def addon_xml_body(addon):
    with open(os.path.join(ROOT, addon, "addon.xml"), encoding="utf-8") as fh:
        xml = fh.read()
    return re.sub(r"^<\?xml[^>]*\?>\s*", "", xml).rstrip()


def link_list(folder):
    """All files and sub folders of a docs folder as HTML links (index.html itself excluded)."""
    links = []
    for name in sorted(os.listdir(folder)):
        if name in ("index.html", ".nojekyll"):
            continue
        links.append(name + "/" if os.path.isdir(os.path.join(folder, name)) else name)
    return "\n".join('<li><a href="%s">%s</a></li>' % (n, n) for n in links)


def write_indexes(cfg, repo_zip, beta_zip):
    """Kodi reads index.html as a directory listing and caches it. Files missing from that listing
    (e.g. addons.xml.md5) are then treated as non-existent until Kodi restarts. So every folder in
    docs/ gets an index.html that lists ALL of its files and sub folders."""
    for folder, dirs, files in os.walk(DOCS):
        rel = os.path.relpath(folder, DOCS)
        if rel == "." and BETA:
            intro = ('<h1>Filename Search (Dateisuche) for Kodi – beta channel</h1>\n'
                     '<p>Beta repository: <a href="%s">%s</a><br>\n'
                     'Source code and instructions: <a href="%s">%s</a></p>\n' % (beta_zip, beta_zip, cfg["site"], cfg["site"]))
            title = "Filename Search for Kodi – beta"
        elif rel == ".":
            intro = ('<h1>Filename Search (Dateisuche) for Kodi</h1>\n'
                     '<p>Install this repository in Kodi: <a href="%s">%s</a><br>\n'
                     'Optional, for test versions: <a href="%s">%s</a><br>\n'
                     'Source code and instructions: <a href="%s">%s</a></p>\n'
                     % (repo_zip, repo_zip, beta_zip, beta_zip, cfg["site"], cfg["site"]))
            title = "Filename Search for Kodi"
        else:
            intro = '<h1>%s</h1>\n<p><a href="../">../</a></p>\n' % rel
            title = rel
        with open(os.path.join(folder, "index.html"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write('<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>%s</title></head>\n<body>\n%s'
                     '<ul>\n%s\n</ul>\n</body></html>\n' % (title, intro, link_list(folder)))


def main():
    cfg = config()
    if "YOUR-" in cfg["provider"] + cfg["github_user"]:
        print("WARNING: config.json still contains placeholders (YOUR-NAME / YOUR-GITHUB-USER)")
    apply_config(cfg)
    write_licenses(cfg)
    fill_readme(cfg)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "strings.py")], check=True)

    if os.path.isdir(DOCS):
        shutil.rmtree(DOCS)
    os.makedirs(DOCS)
    bodies = []
    for addon in ([PLUGIN, BETA_REPO] if BETA else ADDONS):
        ver = addon_version(addon)
        out = os.path.join(DOCS, addon)
        os.makedirs(os.path.join(out, "resources"))
        zip_addon(addon, os.path.join(out, "%s-%s.zip" % (addon, ver)))
        shutil.copy(os.path.join(ROOT, addon, "resources", "icon.png"), os.path.join(out, "resources", "icon.png"))
        bodies.append(addon_xml_body(addon))
        print("packed %s %s" % (addon, ver))

    # Repository zips also in the root folder, for "Install from zip file"
    repo_zip = "%s-%s.zip" % (REPO, addon_version(REPO))
    beta_zip = "%s-%s.zip" % (BETA_REPO, addon_version(BETA_REPO))
    for repo, name in ([(BETA_REPO, beta_zip)] if BETA else [(REPO, repo_zip), (BETA_REPO, beta_zip)]):
        shutil.copy(os.path.join(DOCS, repo, name), os.path.join(DOCS, name))

    addons_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n%s\n</addons>\n' % "\n".join(bodies)
    with open(os.path.join(DOCS, "addons.xml"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(addons_xml)
    with open(os.path.join(DOCS, "addons.xml.md5"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(hashlib.md5(addons_xml.encode("utf-8")).hexdigest())

    write_indexes(cfg, repo_zip, beta_zip)
    # GitHub Pages must not run Jekyll (it would hide some files)
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print("docs/ ready (%s channel): %s" % ("beta" if BETA else "stable", cfg["beta_url"] if BETA else cfg["base_url"]))


if __name__ == "__main__":
    main()
