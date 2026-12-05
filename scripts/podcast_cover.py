#!/usr/bin/env python3
"""
The podcast's cover: "External" over "Yeonsol Kim", white on black, in the site's own face.

Podcast apps show a show's artwork beside its name, from the feed's <itunes:image>, which
`narration.cover` in _config.yml gives (_narrator/feed.py). Apple wants it square, 1400 to
3000 px, PNG or JPEG, in RGB; this draws it at 3000 px, RGB with no alpha, into
assets/images/podcast-cover.png.

The title is New Computer Modern Book, the face the site sets its text in
(assets/fonts/new-computer-modern/), 70% of the width across and centred a little above the
middle; the author is the same face in its small capitals, letterspaced, near the foot. The
title still reads at 60 px, the smallest a list shows; the author does not need to, since
every app prints the author beside the artwork.

    python3 scripts/podcast_cover.py

Needs Pillow with its Raqm layout, which sets the font's small capitals (Raqm needs FriBiDi:
`brew install fribidi` on a Mac). Apps keep artwork they have fetched under its URL, so a
new design should be saved under a new file name, and `narration.cover` pointed at it.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets" / "fonts" / "new-computer-modern" / "NewCM10-Book.woff2"
OUT = ROOT / "assets" / "images" / "podcast-cover.png"

SIZE = 3000
BACKGROUND = (0, 0, 0)
INK = (255, 255, 255)

TITLE = "External"
TITLE_WIDTH = 0.70        # of the cover
TITLE_RAISE = 0.03        # the title's capitals sit centred this far (of the cover) above the middle
AUTHOR = "Yeonsol Kim"
AUTHOR_SIZE = 0.27        # of the title's size
AUTHOR_TRACKING = 0.12    # em, between letters
AUTHOR_BASELINE = 0.86    # of the cover, from the top


def draw() -> Image.Image:
    probe = ImageFont.truetype(str(FONT), 1000)
    left, _, right, _ = probe.getbbox(TITLE)
    title = ImageFont.truetype(str(FONT), round(SIZE * TITLE_WIDTH * 1000 / (right - left)))
    author = ImageFont.truetype(str(FONT), round(title.size * AUTHOR_SIZE))

    image = Image.new("RGB", (SIZE, SIZE), BACKGROUND)
    canvas = ImageDraw.Draw(image)

    cap_height = -title.getbbox("E", anchor="ls")[1]
    baseline = SIZE / 2 + cap_height / 2 - SIZE * TITLE_RAISE
    canvas.text((SIZE / 2, baseline), TITLE, font=title, fill=INK, anchor="ms")

    # Letter by letter, to space them: Pillow has no letterspacing of its own.
    small_caps = {"features": ["smcp"]}
    advances = [author.getlength(c, **small_caps) for c in AUTHOR]
    tracking = AUTHOR_TRACKING * author.size
    x = (SIZE - sum(advances) - tracking * (len(AUTHOR) - 1)) / 2
    for character, advance in zip(AUTHOR, advances):
        canvas.text((x, SIZE * AUTHOR_BASELINE), character, font=author, fill=INK, anchor="ls",
                    **small_caps)
        x += advance + tracking
    return image


def main() -> int:
    if not features.check("raqm"):
        print("podcast_cover.py: Pillow has no Raqm layout here, so it cannot set the font's "
              "small capitals (Raqm needs FriBiDi: `brew install fribidi` on a Mac)",
              file=sys.stderr)
        return 1
    draw().save(OUT, optimize=True)
    print(OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
