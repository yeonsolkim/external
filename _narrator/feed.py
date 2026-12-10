"""podcast.xml — one episode per published page, from the site manifests."""
from __future__ import annotations

import datetime as _dt
import email.utils
import re
from xml.sax.saxutils import escape, quoteattr


def _rfc822(iso: str) -> str:
    if not iso:
        return email.utils.format_datetime(_dt.datetime.now(_dt.timezone.utc))
    try:
        when = _dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return email.utils.format_datetime(_dt.datetime.now(_dt.timezone.utc))
    if when.tzinfo is None:
        when = when.replace(tzinfo=_dt.timezone.utc)
    return email.utils.format_datetime(when)


def _plain(text: str) -> str:
    """Page descriptions carry $TeX$; podcast apps show them as text."""
    return re.sub(r"\$([^$]+)\$", r"\1", text)


_NUMBER = re.compile(r"^\s*\d+(?:\.\d+)*\.?\s+(?=\S)")


def episode_title(title: str) -> str:
    """A page's title as podcasts show it, without its number: "1.2 Duality and Local
    Properties of Sets" -> "Duality and Local Properties of Sets". The number places a page
    in its book, and the feed mixes books; Apple also asks for titles without episode numbers."""
    return _NUMBER.sub("", title, count=1) or title


def _duration(seconds: float) -> str:
    total = int(round(seconds))
    return "%d:%02d:%02d" % (total // 3600, total % 3600 // 60, total % 60)


def _category(category: str, subcategory: str) -> str:
    """Apple nests a subcategory in its category: Science, then Mathematics within it."""
    if not subcategory:
        return "<itunes:category text=%s/>" % quoteattr(category)
    return "<itunes:category text=%s><itunes:category text=%s/></itunes:category>" % (
        quoteattr(category), quoteattr(subcategory))


def build(manifests: list, cfg: dict) -> str:
    """`manifests` are site manifests (see publish.site_manifest); newest first in the feed."""
    site = cfg["site_url"]
    # Pages published the same day are ordered by URL, so every machine lists them alike.
    items = sorted(manifests, key=lambda m: (m.get("published_at") or "", m["url"]), reverse=True)
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"'
        ' xmlns:podcast="https://podcastindex.org/namespace/1.0"'
        ' xmlns:atom="http://www.w3.org/2005/Atom">',
        "<channel>",
        "<title>%s</title>" % escape(cfg["title"]),
        "<link>%s/</link>" % escape(site),
        '<atom:link href=%s rel="self" type="application/rss+xml"/>' % quoteattr(site + "/podcast.xml"),
        "<language>%s</language>" % escape(cfg.get("language") or "en"),
        "<description>%s</description>" % escape(cfg.get("description") or cfg["title"]),
        "<itunes:author>%s</itunes:author>" % escape(cfg.get("author") or ""),
        "<itunes:explicit>false</itunes:explicit>",
        "<itunes:type>episodic</itunes:type>",
        _category(cfg.get("category") or "Science", cfg.get("subcategory") or ""),
    ]
    # lastBuildDate is derived from the content, never from the clock: the feed is committed,
    # and a timestamp that moved on every run made CI commit a "change" after every push.
    newest = max((m.get("generated") or "" for m in items), default="")
    if newest:
        out.append("<lastBuildDate>%s</lastBuildDate>" % _rfc822(newest + "T00:00:00+00:00" if len(newest) == 10 else newest))
    if cfg.get("cover"):
        cover = cfg["cover"] if cfg["cover"].startswith("http") else site + cfg["cover"]
        out.append("<itunes:image href=%s/>" % quoteattr(cover))
        out.append("<image><url>%s</url><title>%s</title><link>%s/</link></image>" % (
            escape(cover), escape(cfg["title"]), escape(site)))
    for m in items:
        page = site + m["url"]
        # The URL the episode was first published at (publish.py); once the page moves, the
        # guid is no longer its link.
        guid = m.get("guid") or page
        out += [
            "<item>",
            "<title>%s</title>" % escape(episode_title(m["title"])),
            "<link>%s</link>" % escape(page),
            '<guid isPermaLink="%s">%s</guid>' % ("true" if guid == page else "false", escape(guid)),
            "<pubDate>%s</pubDate>" % _rfc822(m.get("published_at") or ""),
            "<description>%s</description>" % escape(_plain(m.get("description") or episode_title(m["title"])) + " Read the page at " + page),
            '<enclosure url=%s length="%d" type="audio/mpeg"/>' % (quoteattr(m["stable"]), int(m.get("bytes") or 0)),
            "<itunes:duration>%s</itunes:duration>" % _duration(m.get("duration") or 0),
            "<itunes:episodeType>full</itunes:episodeType>",
        ]
        if m.get("chapters_url"):
            out.append('<podcast:chapters url=%s type="application/json+chapters"/>' % quoteattr(m["chapters_url"]))
        if m.get("transcript_url"):
            out.append('<podcast:transcript url=%s type="text/vtt" language=%s/>' % (
                quoteattr(m["transcript_url"]), quoteattr(m.get("lang") or cfg.get("language") or "en")))
        out.append("</item>")
    out += ["</channel>", "</rss>", ""]
    return "\n".join(out)
