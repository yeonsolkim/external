"""
Stage 3 — voice: lecture scripts -> one mastered mp3 per post, with exact section
offsets and ID3 chapters.

    _audio/cache/<key>.flac + .json     one per section; key = AUDIO_VERSION | tts model |
                                        voice | instructions | script text. Lossless, so a
                                        page can be re-assembled without re-synthesis.
    _audio/<url path>.mp3               the page: sections joined with silence, loudness
                                        normalised (EBU R128, -16 LUFS), 128 kbps mono
    _audio/<url path>.json              manifest: sections with start/duration, chapters

Synthesis is per paragraph (the API takes 4096 chars; a paragraph is also the natural
unit of a pause, so a paragraph must never stop inside a sentence — the script stage
guarantees that, see lint.py). Paragraphs are joined with PARA_GAP of silence, sections with
SECTION_GAP; leading/trailing silence from the engine is trimmed first so the gaps are
ours and the offsets are exact. Durations come from sample counts, not from probing.
"""
from __future__ import annotations

import array
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple, Optional

from . import feed, realtime, tts
from .prompts import PROMPT_VERSION
from .script import _sha, post_dir, read_md
from .skeleton import Section, Skeleton

AUDIO_VERSION = 1
# What assembling makes of the recordings — mastering and the chapters the mp3 carries. It is in
# the page key and in no section key, so a change assembles every page again from the cached
# sections and synthesises nothing. 2: chapters are a page's top-level units (chapters_for),
# and the title has no number (feed.episode_title).
PAGE_VERSION = 2
# gpt-4o-mini-tts is shut down on 2027-01-06 (`--model gpt-4o-mini-tts` works until then). What
# it recorded is recorded again with Realtime: the engine is part of every key, so `publish`
# does not find those pages under the Realtime keys.
LEGACY_TTS_MODEL = "gpt-4o-mini-tts"
DEFAULT_TTS_MODEL = "gpt-realtime-2.1-mini"
DEFAULT_VOICE = "cedar"
INSTRUCTIONS = (
    "You are a university lecturer delivering a formal mathematics lecture to an audience "
    "that cannot see the board. Tone: calm, precise, authoritative and warm. Pace: measured, "
    "a little slower than conversation, with clear pauses at commas and at the end of every "
    "sentence, and a slight pause before and after each mathematical expression. Read "
    "letters that name variables as letters. Never rush a formula."
)
# The last sentence asks for slower formulas, and it works only through pauses. Whatever it is
# told, a Realtime model speaks at about 5.6 syllables a second, formulas and prose alike
# (measured 2026-11-15 on the published recordings and on seven sampled directions); asked to
# slow formulas, it pauses longer, mostly at the commas the script phrases them with (prompts.py,
# principle 3). Five sections regenerated with both came out 7% slower in formula sentences and
# 9% in prose, and two takes of one script differ by up to 9%, so expect a calmer reading
# overall rather than a separate tempo for formulas. Asked for a measured pace overall while
# labels were still spelled out, it read "1 point 1 point 3" at a crawl; a formula-only sentence
# that did not name result numbers split "Theorem … 2.2.3". This one names them.
REALTIME_INSTRUCTIONS = (
    "You are a university lecturer recording a formal lecture for an audience that cannot see "
    "the board. Speak in a calm, natural voice. Read letters that name variables as letters. "
    "Read every formula slowly and deliberately, at about three quarters of the speed of the "
    "prose around it, as a lecturer does while writing it on the board, with a short pause "
    "between its parts; the prose, and result numbers such as 2.2.3 or two point one point "
    "eighteen, stay at your normal pace."
)


def is_realtime(model: str) -> bool:
    return model.startswith("gpt-realtime")


def instructions_for(model: str) -> str:
    return REALTIME_INSTRUCTIONS if is_realtime(model) else INSTRUCTIONS


PARA_GAP = 0.6         # seconds between paragraphs
SENTENCE_GAP = 0.3     # between chunks of one long paragraph
SECTION_GAP = 1.2      # between sections
MAX_CHARS = 3500
TRIM_THRESHOLD = 250   # |sample| below this is silence (of 32767)
TRIM_KEEP = 0.10       # seconds of engine silence kept at each end
LOUDNESS = "I=-16:TP=-1.5:LRA=11"

SR = tts.SAMPLE_RATE
BPS = tts.BYTES_PER_SAMPLE


class VoiceError(Exception):
    pass


# ----------------------------------------------------------------------------- text
def canonical(body: str) -> str:
    return "\n".join(line.rstrip() for line in body.strip().split("\n"))


def spoken_text(body: str, model: str) -> str:
    """What the engine is given: the script with its labels made unambiguous for that engine."""
    if not is_realtime(model):
        return spoken_labels(body)
    return _relabel(body, _realtime_label)


def spoken_labels(text: str) -> str:
    """'Theorem 2.2.3' -> 'Theorem 2 point 2 point 3', so the engine never says 'two two three'.
    A section number that opens a line ('1.1.1 Traders.') is spelled out the same way."""
    return _relabel(text, lambda parts: " point ".join(parts))


def _realtime_label(parts: list) -> str:
    """A Realtime model reads '1.1.1' and 'Theorem 2.2.1' naturally as written — spelled out
    as '1 point 1 point 1' it read them slowly, word by word. But after a point it may read a
    number of two digits or more digit by digit, '2.1.18' as 'two point one point one eight',
    and does so only some of the time; such a label is given in words, which it reads as said."""
    if all(len(part) == 1 for part in parts[1:]):
        return ".".join(parts)
    return " point ".join(realtime.spell(int(part)) for part in parts)


def _relabel(text: str, spoken) -> str:
    """Rewrite every result label ('Theorem 2.2.3') and every section number that opens a line
    ('1.1.1 Traders.') with `spoken`, which takes the label's numbers as strings."""
    def each(match: "re.Match") -> str:
        return match.group(1) + spoken(match.group(2).split("."))
    text = re.sub(r"\b([A-Z][a-z]+ )(\d+(?:\.\d+)+)\b", each, text)
    return re.sub(r"(?m)^([ \t]*)(\d+(?:\.\d+)+)\b", each, text)


def chunks(body: str) -> list:
    """-> [(text, gap_before_seconds)]: paragraphs, long ones split at sentence ends."""
    out = []
    for para in re.split(r"\n\s*\n", canonical(body)):
        para = re.sub(r"\s+", " ", para).strip()
        if not para:
            continue
        gap = PARA_GAP
        if len(para) <= MAX_CHARS:
            out.append((para, gap))
            continue
        buf = ""
        for sentence in re.split(r"(?<=[.!?])\s+", para):
            if buf and len(buf) + 1 + len(sentence) > MAX_CHARS:
                out.append((buf, gap))
                gap = SENTENCE_GAP
                buf = sentence
            else:
                buf = (buf + " " + sentence).strip()
        if buf:
            out.append((buf, gap))
    if out:
        out[0] = (out[0][0], 0.0)
    return out


def section_key(body: str, voice: str, model: str, instructions: Optional[str] = None,
                take: int = 1) -> str:
    """Identity of a section's recording: everything that shapes the sound, the engine included,
    and the take (`Script`). Take 1 adds nothing, so a key never asked for another take stands."""
    if instructions is None:
        instructions = instructions_for(model)
    fields = [str(AUDIO_VERSION), model, voice, instructions]
    if is_realtime(model):
        fields.append(realtime.signature())
    if take > 1:
        fields.append("take %d" % take)
    material = "|".join(fields + [canonical(body)])
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def page_key(section_keys: list) -> str:
    """Identity of an assembled page: the ordered section audio plus PAGE_VERSION."""
    material = "page|%d|%d|" % (AUDIO_VERSION, PAGE_VERSION) + "\n".join(section_keys)
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


# ----------------------------------------------------------------------------- pcm
def silence(seconds: float) -> bytes:
    return b"\x00" * (int(round(seconds * SR)) * BPS)


def trim(pcm: bytes) -> bytes:
    samples = array.array("h")
    samples.frombytes(pcm)
    n = len(samples)
    start, end = 0, n
    while start < n and abs(samples[start]) < TRIM_THRESHOLD:
        start += 1
    while end > start and abs(samples[end - 1]) < TRIM_THRESHOLD:
        end -= 1
    keep = int(TRIM_KEEP * SR)
    start = max(0, start - keep)
    end = min(n, end + keep)
    return samples[start:end].tobytes()


def seconds(pcm: bytes) -> float:
    return len(pcm) / (SR * BPS)


# ----------------------------------------------------------------------------- ffmpeg
def ffmpeg() -> str:
    path = shutil.which("ffmpeg")
    if not path:
        raise VoiceError("ffmpeg not found on PATH (brew install ffmpeg)")
    return path


def encode_flac(pcm: bytes, path: str) -> None:
    """Written to a temporary name and renamed, so a reader never sees a half-written file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".%d.tmp.flac" % os.getpid()
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1",
                    "-i", "pipe:0", "-c:a", "flac", tmp], input=pcm, check=True)
    os.replace(tmp, path)


def decode_flac(path: str) -> bytes:
    result = subprocess.run([ffmpeg(), "-v", "error", "-i", path, "-f", "s16le", "-ar", str(SR),
                             "-ac", "1", "pipe:1"], capture_output=True, check=True)
    return result.stdout


def measure_loudness(pcm_path: str) -> dict:
    result = subprocess.run(
        [ffmpeg(), "-hide_banner", "-nostats", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", pcm_path,
         "-af", "loudnorm=%s:print_format=json" % LOUDNESS, "-f", "null", "-"],
        capture_output=True, text=True, check=True)
    match = re.search(r"\{.*\}", result.stderr, re.S)
    if not match:
        raise VoiceError("loudnorm measurement produced no JSON:\n" + result.stderr[-800:])
    return json.loads(match.group(0))


def encode_mp3(pcm_path: str, metadata_path: str, out_path: str, measured: dict) -> None:
    filt = "loudnorm=%s:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true" % (
        LOUDNESS, measured["input_i"], measured["input_tp"], measured["input_lra"],
        measured["input_thresh"], measured["target_offset"])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    subprocess.run(
        [ffmpeg(), "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", pcm_path,
         "-i", metadata_path, "-map_metadata", "1", "-map_chapters", "1",
         "-af", filt, "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k",
         "-id3v2_version", "3", "-write_xing", "1", out_path],
        check=True)


def ffmetadata(title: str, artist: str, album: str, chapters: list) -> str:
    def esc(value: str) -> str:
        return re.sub(r"([=;#\\\n])", r"\\\1", value)
    lines = [";FFMETADATA1", "title=" + esc(title), "artist=" + esc(artist), "album=" + esc(album),
             "genre=Speech"]
    for chapter in chapters:
        lines += ["[CHAPTER]", "TIMEBASE=1/1000", "START=%d" % int(round(chapter["start"] * 1000)),
                  "END=%d" % int(round(chapter["end"] * 1000)), "title=" + esc(chapter["title"])]
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------------------- sections
def synth_section(body: str, voice: str, model: str, instructions: Optional[str] = None, log=print) -> tuple:
    """-> (pcm, parts) where parts = [{"chars", "start", "duration"}] within the section."""
    if instructions is None:
        instructions = instructions_for(model)
    pieces = chunks(spoken_text(body, model))
    pcm = b""
    parts = []
    for text, gap in pieces:
        audio = trim(tts.synth(text, voice=voice, model=model, instructions=instructions))
        if pcm:
            pcm += silence(gap)
        parts.append({"chars": len(text), "start": round(seconds(pcm), 3), "duration": round(seconds(audio), 3)})
        pcm += audio
    return pcm, parts


def cached_section(cache_dir: str, key: str) -> Optional[dict]:
    meta_path = os.path.join(cache_dir, key + ".json")
    flac_path = os.path.join(cache_dir, key + ".flac")
    if os.path.exists(meta_path) and os.path.exists(flac_path):
        with open(meta_path, encoding="utf-8") as handle:
            return json.load(handle)
    return None


_key_locks: dict = {}
_key_locks_guard = threading.Lock()


def _lock_for(key: str) -> threading.Lock:
    with _key_locks_guard:
        return _key_locks.setdefault(key, threading.Lock())


def ensure_section(cache_dir: str, section_id: str, body: str, voice: str, model: str, log=print,
                   take: int = 1) -> dict:
    key = section_key(body, voice, model, take=take)
    meta = cached_section(cache_dir, key)
    if meta:
        return meta
    with _lock_for(key):                      # posts are processed in parallel; pay for a key once
        meta = cached_section(cache_dir, key)
        if meta:
            return meta
        pcm, parts = synth_section(body, voice, model, log=log)
        encode_flac(pcm, os.path.join(cache_dir, key + ".flac"))
        meta = {"key": key, "section": section_id, "voice": voice, "model": model,
                "duration": round(seconds(pcm), 3), "chars": sum(p["chars"] for p in parts), "parts": parts}
        if take > 1:
            meta["take"] = take
        tmp = os.path.join(cache_dir, key + ".json.tmp")
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(meta, handle, indent=2)
        os.replace(tmp, os.path.join(cache_dir, key + ".json"))
    log("  synthesised %-40s %6.1fs  %d chars" % (section_id, meta["duration"], meta["chars"]))
    return meta


# ----------------------------------------------------------------------------- pages
class Script(NamedTuple):
    """A section's lecture script as a page is built from it.

    `take` above 1 asks for a new recording of the same text — for a reading the checks let
    through, as Definition 1.3.1 of 1.3 Lattices went out on 2026-11-17, "one point three" for
    1.3.1. Set `take: 2` in the script's front matter: it is part of the audio key, so only that
    section is recorded again and the page gets a new key, hence new immutable URLs. Deleting a
    recording from the bucket instead would put the new audio under the old keys, where caches
    keep serving the old file and `publish` sees nothing to re-point."""
    section: Section
    body: str
    take: int = 1


def scripts_for(skel: Skeleton, narration_root: str) -> list:
    """[Script] in reading order; refuses to build a page with holes.

    A script is out of date when the page moved under it, or when it was generated with an
    older prompt — the rule `script` applies, so that a prompt bump reaches CI through
    `publish`. A script edited by hand is never out of date because of the prompt."""
    directory = post_dir(narration_root, skel)
    out = []
    missing, stale = [], []
    for section in skel.sections:
        if section.skip or (section.words == 0 and section.math == 0):
            continue
        meta, body = read_md(os.path.join(directory, section.id + ".md"))
        edited = bool(meta.get("body")) and meta.get("body") != _sha(body)
        if not body:
            missing.append(section.id)
        elif meta.get("source") != section.hash:
            stale.append(section.id)
        elif meta.get("prompt") != PROMPT_VERSION and not edited:
            stale.append(section.id)
        take = meta.get("take") or "1"
        if not take.isdigit() or int(take) < 1:
            raise VoiceError("%s: take must be a whole number from 1, not %r" % (section.id, take))
        out.append(Script(section, body, int(take)))
    if missing:
        raise VoiceError("no script for: %s — run `script` first" % ", ".join(missing))
    if stale:
        raise VoiceError("scripts out of date: %s — run `script` first" % ", ".join(stale))
    return out


def ensure_sections(scripts: list, cache_dir: str, voice: str, model: str, workers: int = 4,
                    fetch=None, log=print) -> list:
    """Make every section's audio exist in the local cache; returns the cache metas in order.

    `fetch(key) -> bool` may pull a section from a remote mirror before synthesis is paid for.
    """
    jobs = [(script, section_key(script.body, voice, model, take=script.take)) for script in scripts]

    def work(job: tuple) -> dict:
        script, key = job
        if cached_section(cache_dir, key) is None and fetch is not None and fetch(key):
            log("  fetched     %-40s from the mirror" % script.section.id)
        return ensure_section(cache_dir, script.section.id, script.body, voice, model, log=log,
                              take=script.take)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return list(pool.map(work, jobs))


def assemble_page(skel: Skeleton, scripts: list, metas: list, cache_dir: str, out_mp3: str,
                  out_json: str, voice: str, model: str, artist: str = "", album: str = "",
                  log=print) -> dict:
    """Sections (from the cache) -> mastered mp3 + manifest. No network."""
    page = b""
    entries = []
    for (section, *_), meta in zip(scripts, metas):
        pcm = decode_flac(os.path.join(cache_dir, meta["key"] + ".flac"))
        if page:
            page += silence(SECTION_GAP)
        start = seconds(page)
        page += pcm
        entries.append({
            "id": section.id, "title": section.title, "kind": section.kind, "level": section.level,
            "start": round(start, 3), "duration": round(seconds(pcm), 3),
            "source": section.hash, "audio": meta["key"],
            "parent": section.parent, "proves": section.proves,
        })
    total = seconds(page)

    # A unit that is read as several sections — a subsection holding a statement, say — also
    # gets an entry, spanning its children. The audio is one timeline, so a parent's range is
    # exactly its children's: every level is playable without synthesising anything twice.
    narrated = {script.section.id for script in scripts}
    spans = {}
    for (section, *_), entry in zip(scripts, entries):
        parent = section.parent
        while parent:
            span = spans.setdefault(parent, [entry["start"], 0.0])
            span[0] = min(span[0], entry["start"])
            span[1] = max(span[1], entry["start"] + entry["duration"])
            parent = _parent_of(skel, parent)
    for section in skel.sections:
        if section.id in spans and section.id not in narrated:
            start, end = spans[section.id]
            entries.append({
                "id": section.id, "title": section.title, "kind": section.kind, "level": section.level,
                "start": round(start, 3), "duration": round(end - start, 3),
                "source": section.hash, "audio": None, "parent": section.parent, "proves": None,
                "container": True,
            })
        elif section.id in spans:
            for entry in entries:
                if entry["id"] == section.id:
                    entry["span"] = round(max(spans[section.id][1] - entry["start"], entry["duration"]), 3)
    entries.sort(key=lambda e: (e["start"], e.get("level", 0)))

    chapters = chapters_for(entries, total)

    with tempfile.TemporaryDirectory() as tmp:
        pcm_path = os.path.join(tmp, "page.pcm")
        with open(pcm_path, "wb") as handle:
            handle.write(page)
        meta_path = os.path.join(tmp, "chapters.ffmeta")
        with open(meta_path, "w", encoding="utf-8") as handle:
            handle.write(ffmetadata(feed.episode_title(skel.title), artist, album, chapters))
        log("mastering %.1f min: loudness pass 1" % (total / 60))
        measured = measure_loudness(pcm_path)
        log("  measured %s LUFS, true peak %s dBTP -> encoding mp3" % (measured["input_i"], measured["input_tp"]))
        encode_mp3(pcm_path, meta_path, out_mp3, measured)

    manifest = {
        "url": skel.url, "title": skel.title, "lang": skel.lang,
        "page_key": page_key([m["key"] for m in metas]),
        "audio": os.path.basename(out_mp3), "duration": round(total, 3), "bytes": os.path.getsize(out_mp3),
        "voice": voice, "model": model, "audio_version": AUDIO_VERSION, "page_version": PAGE_VERSION,
        "skeleton_hash": skel.hash, "sections": entries, "chapters": chapters,
    }
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
    log("wrote %s (%.1f MB, %.1f min, %d chapters) and %s" % (
        out_mp3, manifest["bytes"] / 1e6, total / 60, len(chapters), out_json))
    return manifest


def chapters_for(entries: list, total: float) -> list:
    """The page's chapters, from its manifest entries in order: its top-level units, each
    until the next — its headings where it has them, a few minutes each, otherwise its
    statements, with transitional prose and proofs folded into the one before them.

    A chapter is what a podcast app lists, and Apple Podcasts heads the transcript with its
    title. Apple asks for chapters of two minutes or more, a few an hour, and places a header
    before the first paragraph it forms at or after the chapter's start: it forms paragraphs
    itself, so a chapter for every statement (17 in 1.2) put headers inside statements. A
    unit inside a heading is no chapter; the in-page player reaches it from `sections`."""
    chapters = []
    for entry in entries:
        if entry.get("parent"):
            continue
        if entry["kind"] in ("prose", "proof") and chapters:
            continue
        chapters.append({"id": entry["id"], "title": entry["title"], "start": entry["start"]})
    for i, chapter in enumerate(chapters):
        chapter["end"] = chapters[i + 1]["start"] if i + 1 < len(chapters) else round(total, 3)
    return chapters


def _parent_of(skel: Skeleton, section_id: str) -> Optional[str]:
    for section in skel.sections:
        if section.id == section_id:
            return section.parent
    return None


def page_paths(skel: Skeleton, audio_root: str) -> tuple:
    key = re.sub(r"\.html?$", "", skel.url.strip("/"))
    return os.path.join(audio_root, key + ".mp3"), os.path.join(audio_root, key + ".json")


def run(skel: Skeleton, narration_root: str = "_narration", audio_root: str = "_audio",
        voice: str = DEFAULT_VOICE, model: str = DEFAULT_TTS_MODEL, workers: int = 4,
        dry_run: bool = False, artist: str = "", album: str = "", log=print) -> dict:
    """Local-only: scripts -> cache -> mp3 under _audio/. The publish stage adds the mirror."""
    scripts = scripts_for(skel, narration_root)
    cache_dir = os.path.join(audio_root, "cache")
    todo = [s for s in scripts if not cached_section(cache_dir, section_key(s.body, voice, model, take=s.take))]
    chars = sum(len(s.body) for s in todo)
    log("%s: %d sections, %d to synthesise (%d chars ≈ %.0f min of speech) with %s/%s" % (
        skel.title, len(scripts), len(todo), chars, chars / 900.0, model, voice))
    if dry_run:
        return {}
    metas = ensure_sections(scripts, cache_dir, voice, model, workers=workers, log=log)
    out_mp3, out_json = page_paths(skel, audio_root)
    manifest = assemble_page(skel, scripts, metas, cache_dir, out_mp3, out_json, voice, model,
                             artist=artist, album=album, log=log)
    log("tts usage this run: %d calls, %d chars, %.1f min of audio" % (
        tts.USAGE["calls"], tts.USAGE["chars"], tts.USAGE["seconds"] / 60))
    return manifest


def samples(text: str, voices: list, model: str, out_dir: str, log=print) -> list:
    """One short mp3 per voice, for choosing by ear."""
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for voice in voices:
        pcm = b""
        for piece, gap in chunks(spoken_text(text, model)):
            if pcm:
                pcm += silence(gap)
            pcm += trim(tts.synth(piece, voice=voice, model=model, instructions=instructions_for(model)))
        name = voice if model == DEFAULT_TTS_MODEL else "%s.%s" % (voice, model)
        path = os.path.join(out_dir, "%s.mp3" % name)
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1",
                        "-i", "pipe:0", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "128k", path],
                       input=pcm, check=True)
        log("  %-8s %5.1fs  %s" % (voice, seconds(pcm), path))
        paths.append(path)
    return paths
