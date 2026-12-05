"""
A page's transcript as WebVTT: the lecture scripts' own words, one cue a sentence, timed by the
recording. Podcast apps show it beside the episode (`<podcast:transcript>` in podcast.xml).

The words are the scripts', which is what was read: realtime.py compares every reading with
its script, word by word, and records it again below 97% agreement. A section starts where
the page manifest says. Within it, each paragraph was recorded as one or more pieces
(voice.chunks, at sentence ends), and the section cache records where each piece starts and
how long it lasts (`parts`), so every paragraph starts on the second. Within a piece, the
sentences share its length in proportion to their characters, each with PAUSE_CHARS more for
the pause that closes it: the engine speaks at an even pace (voice.py), so a sentence lands
within a second or so of its place.

The file opens with the page key and VERSION, so a page whose recording is unchanged keeps its
transcript, and a change here (VERSION) asks for it again (`python3 -m _narrator transcripts`).
"""
from __future__ import annotations

import re
from typing import Optional

from . import voice

VERSION = 1
PAUSE_CHARS = 8          # a sentence's closing pause, in characters of speech
_STAMP = re.compile(r"^NOTE page ([0-9a-f]+), transcript v(\d+)$", re.M)


class TranscriptError(Exception):
    pass


def sentences(paragraph: str) -> list:
    """A paragraph's sentences, split where voice.chunks splits a long paragraph."""
    return [s for s in re.split(r"(?<=[.!?])\s+", paragraph.strip()) if s]


def _paragraphs(text: str) -> list:
    return [p for p in (re.sub(r"\s+", " ", p).strip()
                        for p in re.split(r"\n\s*\n", voice.canonical(text))) if p]


def section_cues(start: float, body: str, meta: dict) -> list:
    """-> [(start, end, sentence)] for one section, in seconds of the page.

    `meta` is the section's cache record (voice.ensure_section): its model, which decides the
    text the engine was given, and `parts`, one per recorded piece."""
    parts = meta.get("parts") or []
    if not parts:
        raise TranscriptError("no part timings recorded")
    shown = _paragraphs(body)
    said = _paragraphs(voice.spoken_text(body, meta.get("model") or voice.DEFAULT_TTS_MODEL))
    if len(shown) != len(said):
        raise TranscriptError("%d paragraphs written, %d spoken" % (len(shown), len(said)))
    cues = []
    k = 0
    for written, spoken in zip(shown, said):
        pieces = voice.chunks(spoken)
        if k + len(pieces) > len(parts):
            raise TranscriptError("more pieces than the %d recorded" % len(parts))
        lines = sentences(written)
        per_piece = [sentences(text) for text, _gap in pieces]
        if sum(len(s) for s in per_piece) != len(lines):
            # Sentences that do not pair up (no known case): the paragraph's sentences share its
            # whole span instead, which still starts and ends on the second.
            first, last = parts[k], parts[k + len(pieces) - 1]
            per_piece = [lines]
            spans = [(first["start"], last["start"] + last["duration"] - first["start"])]
        else:
            spans = [(part["start"], part["duration"]) for part in parts[k:k + len(pieces)]]
        for (text, _gap), part in zip(pieces, parts[k:k + len(pieces)]):
            if part.get("chars") not in (None, len(text)):
                raise TranscriptError("the recording was made from other text")
        k += len(pieces)
        i = 0
        for group, (offset, length) in zip(per_piece, spans):
            weights = [len(s) + PAUSE_CHARS for s in group]
            at = start + offset
            for weight in weights:
                end = at + length * weight / sum(weights)
                cues.append((at, end, lines[i]))
                i += 1
                at = end
    if k != len(parts):
        raise TranscriptError("%d pieces written, %d recorded" % (k, len(parts)))
    return cues


def _clock(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    return "%02d:%02d:%02d.%03d" % (ms // 3_600_000, ms // 60_000 % 60, ms // 1000 % 60, ms % 1000)


def _text(sentence: str) -> str:
    return sentence.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def vtt(page_key: str, sections: list) -> str:
    """`sections`: [(start, body, cache meta)] in reading order -> the page's WebVTT."""
    out = ["WEBVTT", "", "NOTE page %s, transcript v%d" % (page_key, VERSION), ""]
    for start, body, meta in sections:
        for begin, end, sentence in section_cues(start, body, meta):
            out += ["%s --> %s" % (_clock(begin), _clock(end)), _text(sentence), ""]
    return "\n".join(out)


def stamp(text: str) -> Optional[tuple]:
    """(page key, version) a transcript was made for, or None."""
    match = _STAMP.search(text[:400])
    return (match.group(1), int(match.group(2))) if match else None
