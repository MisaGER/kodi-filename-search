#!/usr/bin/env python3
"""Draws the 512x512 icon (film frame + magnifying glass) for the add-on and the repository."""
import os
from PIL import Image, ImageDraw

S = 512
BG = (18, 52, 86)
FILM = (235, 240, 245)
HOLE = (18, 52, 86)
GLASS = (255, 196, 0)


def draw():
    img = Image.new("RGB", (S, S), BG)
    d = ImageDraw.Draw(img)
    # film strip
    d.rounded_rectangle((70, 110, 360, 400), radius=24, fill=FILM)
    for y in range(130, 390, 46):
        d.rounded_rectangle((84, y, 110, y + 26), radius=5, fill=HOLE)
        d.rounded_rectangle((320, y, 346, y + 26), radius=5, fill=HOLE)
    d.rectangle((126, 140, 304, 370), fill=(70, 120, 170))
    # file name lines
    for i, w in enumerate((150, 120, 140)):
        d.rounded_rectangle((140, 170 + i * 40, 140 + w, 190 + i * 40), radius=8, fill=FILM)
    # magnifying glass
    cx, cy, r = 330, 320, 92
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GLASS, width=26)
    d.line((cx + 62, cy + 62, 470, 470), fill=GLASS, width=40)
    d.ellipse((450, 450, 490, 490), fill=GLASS)
    return img


if __name__ == "__main__":
    base = os.path.join(os.path.dirname(__file__), "..")
    icon = draw()
    for target in ("plugin.video.dateisuche/resources/icon.png", "repository.filenamesearch/resources/icon.png"):
        path = os.path.join(base, target)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        icon.save(path, optimize=True)
        print("written", target)
