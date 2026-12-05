#!/usr/bin/env python3
"""
The podcast's cover: "External", white on black, in the site's own face.

Podcast apps show a show's artwork beside its name, from the feed's <itunes:image>, which
`narration.cover` in _config.yml gives (_narrator/feed.py). Apple wants it square, 1400 to
3000 px, PNG or JPEG, with no alpha channel; this draws it at 3000 px, RGB, into OUT.

The title is New Computer Modern Book, the face the site sets its text in
(assets/fonts/new-computer-modern/), 70% of the width across, its capitals centred a little
above the middle. It reads at 60 px, the smallest a list shows. The cover carries the title
alone: every app prints the author beside the artwork.

    python3 scripts/podcast_cover.py

Needs Pillow. Apps keep artwork they have fetched under its URL, so a new design is saved
under a new file name (OUT), and `narration.cover` pointed at it.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets" / "fonts" / "new-computer-modern" / "NewCM10-Book.woff2"
OUT = ROOT / "assets" / "images" / "podcast-cover-2.png"

SIZE = 3000
BACKGROUND = (0, 0, 0)
INK = (255, 255, 255)

TITLE = "External"
TITLE_WIDTH = 0.70        # of the cover
TITLE_RAISE = 0.015       # the title's capitals sit centred this far (of the cover) above the middle


def draw() -> Image.Image:
    probe = ImageFont.truetype(str(FONT), 1000)
    left, _, right, _ = probe.getbbox(TITLE)
    title = ImageFont.truetype(str(FONT), round(SIZE * TITLE_WIDTH * 1000 / (right - left)))

    image = Image.new("RGB", (SIZE, SIZE), BACKGROUND)
    canvas = ImageDraw.Draw(image)
    cap_height = -title.getbbox("E", anchor="ls")[1]
    baseline = SIZE / 2 + cap_height / 2 - SIZE * TITLE_RAISE
    canvas.text((SIZE / 2, baseline), TITLE, font=title, fill=INK, anchor="ms")
    return image


def main() -> int:
    draw().save(OUT, optimize=True)
    print(OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
