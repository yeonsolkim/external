"""Stage 4 — planning, bucket layout, aliases, site manifests, feed. Fake store, no network."""
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from _narrator import feed, publish, siteconfig, tts, voice
from _narrator.script import read_md, write_md
from _narrator.skeleton import build

HTML = ('<html lang="en"><head><link rel="canonical" href="https://x.test/2026/01/02/p.html">'
        '<meta name="description" content="About $A$ and $B$."><meta property="article:published_time" content="2026-01-02T15:00:00+00:00">'
        '<meta name="narrate" content="true"></head><body><article class="post"><h1 class="post-title">P</h1><div class="post-body">'
        '<p>' + 'Intro words here. ' * 12 + '</p><p><strong>Theorem 1.</strong> Let \\(y\\) be ' + 'more words. ' * 10 + '</p>'
        '</div></article></body></html>')
CFG = {"site_url": "https://x.test", "site_title": "Site", "description": "Desc", "title": "Site",
       "author": "Me", "audio_url": "https://audio.test", "cover": "", "category": "Science", "voice": "cedar",
       "language": "en"}


class FakeStore:
    def __init__(self):
        self.objects = {}
        self.copies = []

    def put(self, key, body, content_type, cache_control=""):
        self.objects[key] = bytes(body)

    def put_file(self, key, path, content_type, cache_control=""):
        with open(path, "rb") as handle:
            self.objects[key] = handle.read()

    def get(self, key):
        return self.objects.get(key)

    def head(self, key):
        return {"size": len(self.objects[key])} if key in self.objects else None

    def copy(self, src, dst, content_type, cache_control=""):
        self.copies.append((src, dst))
        self.objects[dst] = self.objects[src]


class Publishing(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = self.tmp.name
        self.narration = os.path.join(root, "_narration")
        self.audio = os.path.join(root, "_audio")
        self.site = os.path.join(root, "_site")
        os.makedirs(self.site)
        self.skel = build(HTML, "p.html")
        self.store = FakeStore()
        self.source = os.path.join(root, "src")
        os.makedirs(self.source)
        self.pub = publish.Publisher(self.store, "https://audio.test", self.site, CFG,
                                     narration_root=self.narration, audio_root=self.audio,
                                     source_dir=self.source, log=lambda m: None)

    def tearDown(self):
        self.tmp.cleanup()

    def scripts(self):
        d = os.path.join(self.narration, "2026", "01", "02", "p")
        for s in self.skel.sections:
            write_md(os.path.join(d, s.id + ".md"), {"section": s.id, "source": s.hash, "body": "x"}, "Script for %s." % s.id)

    def fake_page(self):
        """A page 'assembled' earlier: cache metas + mp3 + manifest with the right page_key."""
        keys = [voice.section_key("Script for %s." % s.id, "cedar", voice.DEFAULT_TTS_MODEL) for s in self.skel.sections]
        cache = os.path.join(self.audio, "cache")
        os.makedirs(cache)
        for k in keys:
            with open(os.path.join(cache, k + ".flac"), "wb") as f:
                f.write(b"flac")
            with open(os.path.join(cache, k + ".json"), "w") as f:
                json.dump({"key": k, "duration": 1.0}, f)
        mp3, js = voice.page_paths(self.skel, self.audio)
        os.makedirs(os.path.dirname(mp3))
        with open(mp3, "wb") as f:
            f.write(b"mp3bytes")
        manifest = {"url": self.skel.url, "title": "P", "lang": "en", "page_key": voice.page_key(keys),
                    "audio": "p.mp3", "duration": 2.0, "bytes": 8, "voice": "cedar", "model": voice.DEFAULT_TTS_MODEL,
                    "audio_version": voice.AUDIO_VERSION, "skeleton_hash": self.skel.hash,
                    "sections": [{"id": s.id, "title": s.title, "kind": s.kind, "level": 2, "start": 0, "duration": 1}
                                 for s in self.skel.sections],
                    "chapters": [{"id": "introduction", "title": "Introduction", "start": 0, "end": 1},
                                 {"id": "theorem-1", "title": "Theorem 1", "start": 1, "end": 2}]}
        with open(js, "w") as f:
            json.dump(manifest, f)
        return manifest

    def test_plan_states(self):
        self.assertEqual(self.pub.plan(self.skel)["state"], "scripts")
        self.scripts()
        self.assertEqual(self.pub.plan(self.skel)["state"], "synthesise")
        self.assertGreater(self.pub.plan(self.skel)["minutes"], 0)
        self.fake_page()
        self.assertEqual(self.pub.plan(self.skel)["state"], "assembled")
        self.store.objects["o/%s.json" % self.pub.plan(self.skel)["page_key"]] = b"{}"
        self.assertEqual(self.pub.plan(self.skel)["state"], "published")

    def test_unmarked_post_is_skipped(self):
        unmarked = build(HTML.replace('<meta name="narrate" content="true">', ''), "p.html")
        self.assertFalse(unmarked.narrate)
        self.assertEqual(self.pub.plan(unmarked)["state"], "skip")
        self.assertIn("narration: true", self.pub.plan(unmarked)["why"])

    def test_short_post_is_skipped(self):
        short = build(HTML.replace("Intro words here. " * 12, "Hi.").replace("more words. " * 10, "ok."), "p.html")
        self.assertEqual(self.pub.plan(short)["state"], "skip")

    def counting_heads(self):
        heads = []
        real = self.store.head
        self.store.head = lambda key: heads.append(key) or real(key)
        return heads

    def test_a_legacy_recording_is_recorded_again_with_the_current_engine(self):
        """gpt-4o-mini-tts recorded the page, in the bucket and in the committed manifest, from
        the scripts as they are now: every section is recorded again, the old page never asked for."""
        self.scripts()
        keys = [voice.section_key("Script for %s." % s.id, "cedar", voice.LEGACY_TTS_MODEL)
                for s in self.skel.sections]
        legacy = voice.page_key(keys)
        self.store.objects["o/%s.json" % legacy] = b"{}"
        for k in keys:
            self.store.objects["cache/%s.json" % k] = b"{}"
        path = os.path.join(self.source, "audio", "2026", "01", "02", "p.json")
        os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            json.dump({"url": self.skel.url, "page_key": legacy}, f)
        heads = self.counting_heads()
        p = self.pub.plan(self.skel)
        self.assertEqual((p["state"], p["model"]), ("synthesise", voice.DEFAULT_TTS_MODEL))
        self.assertEqual(p["to_synth"], len(self.skel.sections))
        self.assertEqual(p["keys"][1], voice.section_key("Script for %s." % self.skel.sections[1].id,
                                                         "cedar", voice.DEFAULT_TTS_MODEL))
        self.assertNotIn("o/%s.json" % legacy, heads)

    def test_a_current_recording_stays_published_for_one_head(self):
        self.scripts()
        p = self.pub.plan(self.skel)
        self.store.objects["o/%s.json" % p["page_key"]] = b"{}"
        heads = self.counting_heads()
        p = self.pub.plan(self.skel)
        self.assertEqual((p["state"], p["model"]), ("published", voice.DEFAULT_TTS_MODEL))
        self.assertEqual(len(heads), 1)

    def test_a_retake_records_one_section_again_under_a_new_page_key(self):
        """`take: 2` (voice.Script): that section is recorded again, the others are reused, and the
        page gets a new key — new immutable URLs, re-pointed aliases — not new audio under the old."""
        self.scripts()
        published = self.fake_page()
        self.store.objects["o/%s.json" % published["page_key"]] = b"{}"
        self.assertEqual(self.pub.plan(self.skel)["state"], "published")
        path = os.path.join(self.narration, "2026", "01", "02", "p", "theorem-1.md")
        meta, body = read_md(path)
        meta["take"] = "2"
        write_md(path, meta, body)
        p = self.pub.plan(self.skel)
        self.assertEqual((p["state"], p["to_synth"], p["to_fetch"]), ("synthesise", 1, 0))
        self.assertNotEqual(p["page_key"], published["page_key"])
        intro, theorem = [voice.section_key("Script for %s." % s.id, "cedar", voice.DEFAULT_TTS_MODEL)
                          for s in self.skel.sections]
        self.assertEqual(p["keys"][0], intro)
        self.assertEqual(p["keys"][1], voice.section_key("Script for theorem-1.", "cedar",
                                                         voice.DEFAULT_TTS_MODEL, take=2))
        self.assertNotEqual(p["keys"][1], theorem)

    def test_a_failed_reading_keeps_the_sections_already_recorded(self):
        self.scripts()

        def synth(text, voice, model, instructions="", timeout=0):
            if "theorem" in text:
                raise tts.TTSError("not read verbatim after 3 attempts")
            return b"\x00\x10" * 2400

        def flac(pcm, path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(pcm)

        with mock.patch.object(voice.tts, "synth", synth), mock.patch.object(voice, "encode_flac", flac):
            with self.assertRaises(tts.TTSError):
                self.pub.publish_post(self.skel)
        recorded = voice.section_key("Script for introduction.", "cedar", voice.DEFAULT_TTS_MODEL)
        failed = voice.section_key("Script for theorem-1.", "cedar", voice.DEFAULT_TTS_MODEL)
        self.assertIn("cache/%s.flac" % recorded, self.store.objects)
        self.assertIn("cache/%s.json" % recorded, self.store.objects)
        self.assertNotIn("cache/%s.json" % failed, self.store.objects)
        self.assertFalse([k for k in self.store.objects if k.startswith("o/")])    # no page was published

    def test_publish_uploads_then_is_free(self):
        self.scripts()
        manifest = self.fake_page()
        site = self.pub.publish_post(self.skel)
        pk = manifest["page_key"]
        self.assertEqual(self.store.objects["o/%s.mp3" % pk], b"mp3bytes")
        self.assertIn("o/%s.json" % pk, self.store.objects)
        self.assertEqual(self.store.copies, [("o/%s.mp3" % pk, "2026/01/02/p.mp3")])
        self.assertIn("2026/01/02/p.json", self.store.objects)
        chapters = json.loads(self.store.objects["2026/01/02/p.chapters.json"])
        self.assertEqual(chapters["chapters"][1], {"startTime": 1, "title": "Theorem 1", "url": "https://x.test/2026/01/02/p.html#theorem-1"})
        self.assertEqual(site["audio"], "https://audio.test/o/%s.mp3" % pk)
        self.assertEqual(site["stable"], "https://audio.test/2026/01/02/p.mp3")
        self.assertEqual(site["description"], "About $A$ and $B$.")
        self.assertTrue(os.path.exists(os.path.join(self.site, "audio", "2026", "01", "02", "p.json")))
        self.assertTrue(os.path.exists(os.path.join(self.source, "audio", "2026", "01", "02", "p.json")))
        # section cache mirrored
        self.assertEqual(sum(1 for k in self.store.objects if k.startswith("cache/") and k.endswith(".flac")), 2)
        # second run: nothing new
        before = dict(self.store.objects)
        self.pub.publish_post(self.skel)
        self.assertEqual(self.store.objects, before)
        self.assertEqual(len(self.store.copies), 1)

    def test_alias_repointed_when_page_changes(self):
        self.scripts()
        manifest = self.fake_page()
        self.pub.publish_post(self.skel)
        # pretend the alias points at an older page
        self.store.objects["2026/01/02/p.json"] = json.dumps({"page_key": "old"}).encode()
        self.pub.publish_post(self.skel)
        self.assertEqual(len(self.store.copies), 2)

    def test_unpublished_post_loses_its_manifest(self):
        self.scripts()
        self.fake_page()
        self.pub.publish_post(self.skel)
        unmarked = build(HTML.replace('<meta name="narrate" content="true">', ''), "p.html")
        self.pub.publish_post(unmarked)
        self.assertFalse(os.path.exists(os.path.join(self.source, "audio", "2026", "01", "02", "p.json")))
        self.assertFalse(os.path.exists(os.path.join(self.site, "audio", "2026", "01", "02", "p.json")))

    def test_a_dry_run_says_it_would_remove_a_manifest(self):
        # "would remove" is what starts the real run in CI (pages.yml) and what Preview reports.
        self.scripts()
        self.fake_page()
        self.pub.publish_post(self.skel)
        unmarked = build(HTML.replace('<meta name="narrate" content="true">', ''), "p.html")
        said = []
        self.pub.publish_post(unmarked, dry_run=True, log=said.append)
        self.assertIn("would remove", said[-1])
        self.assertTrue(self.pub.has_site_manifest(unmarked.url))
        self.pub.publish_post(unmarked, log=said.append)
        self.assertIn("removed its manifest", said[-1])
        self.assertFalse(self.pub.has_site_manifest(unmarked.url))
        self.pub.publish_post(unmarked, dry_run=True, log=said.append)
        self.assertNotIn("would remove", said[-1])

    def test_orphan_manifest_is_pruned(self):
        self.scripts()
        self.fake_page()
        self.pub.publish_post(self.skel)
        os.makedirs(os.path.join(self.site, "2026", "01", "02"))
        with open(os.path.join(self.site, "2026", "01", "02", "p.html"), "w") as f:
            f.write('<article class="post">x</article>')
        self.assertEqual(self.pub.prune_orphans(), [])
        os.remove(os.path.join(self.site, "2026", "01", "02", "p.html"))
        self.assertEqual(self.pub.prune_orphans(), ["/2026/01/02/p.html"])
        self.assertEqual(self.pub.site_manifests(), [])

    def test_a_page_that_moved_leaves_its_manifest_behind(self):
        # The post moved; its old URL serves a redirect page (_plugins/permalinks.rb), no post.
        self.scripts()
        self.fake_page()
        self.pub.publish_post(self.skel)
        os.makedirs(os.path.join(self.site, "2026", "01", "02"))
        with open(os.path.join(self.site, "2026", "01", "02", "p.html"), "w") as f:
            f.write('<meta http-equiv="refresh" content="0; url=https://x.test/p/">')
        self.assertEqual(self.pub.orphans(), ["/2026/01/02/p.html"])
        # A post at a URL ending in a slash is the index.html in that folder.
        os.makedirs(os.path.join(self.site, "p"))
        with open(os.path.join(self.site, "p", "index.html"), "w") as f:
            f.write('<article class="post">x</article>')
        self.assertTrue(publish.is_post_page(self.site, "/p/"))

    def test_a_moved_episode_keeps_its_guid(self):
        os.makedirs(self.narration, exist_ok=True)
        with open(os.path.join(self.narration, publish.GUIDS_FILE), "w") as f:
            json.dump({self.skel.url: "https://x.test/2025/12/31/old.html"}, f)
        self.pub = publish.Publisher(self.store, "https://audio.test", self.site, CFG,
                                     narration_root=self.narration, audio_root=self.audio,
                                     source_dir=self.source, log=lambda m: None)
        self.scripts()
        self.fake_page()
        site = self.pub.publish_post(self.skel)
        self.assertEqual(site["guid"], "https://x.test/2025/12/31/old.html")
        with open(self.pub.write_feed(), encoding="utf-8") as handle:
            xml = handle.read()
        self.assertIn('<guid isPermaLink="false">https://x.test/2025/12/31/old.html</guid>', xml)
        self.assertIn("<link>https://x.test/2026/01/02/p.html</link>", xml)

    def test_feed(self):
        self.scripts()
        self.fake_page()
        self.pub.publish_post(self.skel)
        path = self.pub.write_feed()
        self.assertTrue(os.path.exists(os.path.join(self.source, "podcast.xml")))
        with open(path, encoding="utf-8") as handle:
            xml = handle.read()
        self.assertIn("<title>P</title>", xml)
        self.assertIn('<enclosure url="https://audio.test/2026/01/02/p.mp3" length="8" type="audio/mpeg"/>', xml)
        self.assertIn("<pubDate>Fri, 02 Jan 2026 15:00:00 +0000</pubDate>", xml)
        self.assertIn("About A and B. Read the page at https://x.test/2026/01/02/p.html", xml)
        self.assertIn('<podcast:chapters url="https://audio.test/2026/01/02/p.chapters.json"', xml)
        self.assertIn('<guid isPermaLink="true">https://x.test/2026/01/02/p.html</guid>', xml)
        # deterministic: building the feed twice gives identical bytes
        self.assertEqual(xml, feed.build(self.pub.site_manifests(), CFG))
        self.assertIn("<lastBuildDate>", xml)
        self.assertNotIn("<itunes:image", xml)   # no cover set

    def test_transcript(self):
        self.scripts()
        manifest = self.fake_page()
        # what voice.ensure_section records: the voice, the engine and each piece's timing
        cache = os.path.join(self.audio, "cache")
        model = voice.DEFAULT_TTS_MODEL
        for i, s in enumerate(self.skel.sections):
            body = "Script for %s." % s.id
            key = voice.section_key(body, "cedar", model)
            text = voice.chunks(voice.spoken_text(body, model))[0][0]
            with open(os.path.join(cache, key + ".json"), "w") as f:
                json.dump({"key": key, "voice": "cedar", "model": model, "duration": 1.0,
                           "parts": [{"chars": len(text), "start": 0.0, "duration": 1.0}]}, f)
            manifest["sections"][i].update(audio=key, start=2.0 * i)
        _, js = voice.page_paths(self.skel, self.audio)
        with open(js, "w") as f:
            json.dump(manifest, f)

        site = self.pub.publish_post(self.skel)
        url = "https://x.test/audio/2026/01/02/p.vtt"
        self.assertEqual(site["transcript_url"], url)
        rel = os.path.join("audio", "2026", "01", "02", "p.vtt")
        for root in (self.site, self.source):
            with open(os.path.join(root, rel), encoding="utf-8") as f:
                vtt = f.read()
            self.assertTrue(vtt.startswith("WEBVTT\n"))
            for i, s in enumerate(self.skel.sections):
                self.assertIn("00:00:%02d.000 --> 00:00:%02d.000\nScript for %s.\n" % (2 * i, 2 * i + 1, s.id), vtt)
        with open(self.pub.write_feed(), encoding="utf-8") as f:
            self.assertIn('<podcast:transcript url="%s" type="text/vtt" language="en"/>' % url, f.read())

        # the recording is unchanged: the transcript is kept without the cache being read
        shutil.rmtree(cache)
        for key in [k for k in self.store.objects if k.startswith("cache/")]:
            del self.store.objects[key]
        self.assertEqual(self.pub.publish_post(self.skel)["transcript_url"], url)
        with open(os.path.join(self.source, rel), encoding="utf-8") as f:
            self.assertEqual(f.read(), vtt)

        # a script that is not what was recorded gives no transcript, rather than one out of step
        logged = []
        stale = dict(site, page_key="0" * 64)
        write_md(os.path.join(self.narration, "2026", "01", "02", "p", self.skel.sections[0].id + ".md"),
                 {"section": self.skel.sections[0].id}, "Another script.")
        os.makedirs(cache)
        for s in self.skel.sections:
            key = voice.section_key("Script for %s." % s.id, "cedar", model)
            with open(os.path.join(cache, key + ".json"), "w") as f:
                json.dump({"key": key, "voice": "cedar", "model": model,
                           "parts": [{"chars": 1, "start": 0.0, "duration": 1.0}]}, f)
        self.assertIsNone(self.pub.write_transcript(stale, log=logged.append))
        self.assertIn("is not what was recorded", logged[0])

        # a page no longer narrated loses its transcript with its manifest
        self.pub.remove_site_manifest(site["url"])
        for root in (self.site, self.source):
            self.assertFalse(os.path.exists(os.path.join(root, rel)))

    def test_feed_cover(self):
        # narration.cover: a path on the site becomes its absolute URL, for iTunes and for RSS
        xml = feed.build([], dict(CFG, cover="/assets/images/cover.png"))
        self.assertIn('<itunes:image href="https://x.test/assets/images/cover.png"/>', xml)
        self.assertIn("<image><url>https://x.test/assets/images/cover.png</url><title>Site</title>"
                      "<link>https://x.test/</link></image>", xml)
        xml = feed.build([], dict(CFG, cover="https://cdn.test/cover.png"))
        self.assertIn('<itunes:image href="https://cdn.test/cover.png"/>', xml)

    def test_feed_titles_carry_no_number(self):
        self.assertEqual(feed.episode_title("1.2 Duality and Local Properties of Sets"),
                         "Duality and Local Properties of Sets")
        self.assertEqual(feed.episode_title("1. Groups"), "Groups")
        self.assertEqual(feed.episode_title("1.1.1 Traders"), "Traders")
        for kept in ("Lattices", "3-Manifolds", "1.2", "Theorem 1.2"):
            self.assertEqual(feed.episode_title(kept), kept)
        manifest = {"url": "/a/", "title": "3.2 The Dimension Function", "stable": "https://audio.test/a.mp3"}
        xml = feed.build([manifest], CFG)
        self.assertIn("<title>The Dimension Function</title>", xml)
        self.assertIn("<description>The Dimension Function Read the page at", xml)

    def test_feed_category(self):
        self.assertIn('<itunes:category text="Science"/>', feed.build([], CFG))
        # a subcategory is nested in its category, as Apple asks
        xml = feed.build([], dict(CFG, subcategory="Mathematics"))
        self.assertIn('<itunes:category text="Science"><itunes:category text="Mathematics"/>'
                      '</itunes:category>', xml)
        xml = feed.build([], dict(CFG, category="Kids & Family", subcategory="Education for Kids"))
        self.assertIn('<itunes:category text="Kids &amp; Family"><itunes:category '
                      'text="Education for Kids"/></itunes:category>', xml)


class Config(unittest.TestCase):
    def test_narration_block(self):
        with tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False) as handle:
            handle.write('url: "https://x.test"\ntitle: T\nauthor: A\nnarration:\n  author: Real Name\n  audio_url: https://a.test/  # note\n  voice: onyx\n  cover: /assets/images/c.png   # art\n  category: Science\n  subcategory: Mathematics\nother: 1\n')
            path = handle.name
        try:
            os.environ.pop("AUDIO_BASE_URL", None)
            cfg = siteconfig.load(path)
        finally:
            os.unlink(path)
        self.assertEqual(cfg["site_url"], "https://x.test")
        self.assertEqual(cfg["author"], "Real Name")
        self.assertEqual(cfg["audio_url"], "https://a.test")
        self.assertEqual(cfg["voice"], "onyx")
        self.assertEqual(cfg["cover"], "/assets/images/c.png")
        self.assertEqual((cfg["category"], cfg["subcategory"]), ("Science", "Mathematics"))
        self.assertEqual(cfg["title"], "T")


if __name__ == "__main__":
    unittest.main()


class Parallel(unittest.TestCase):
    def test_two_posts_publish_concurrently(self):
        from concurrent.futures import ThreadPoolExecutor
        with tempfile.TemporaryDirectory() as root:
            store = FakeStore()
            site, source = os.path.join(root, "_site"), os.path.join(root, "src")
            os.makedirs(site); os.makedirs(source)
            pub = publish.Publisher(store, "https://audio.test", site, CFG,
                                    narration_root=os.path.join(root, "_narration"),
                                    audio_root=os.path.join(root, "_audio"), source_dir=source, log=lambda m: None)
            skels = [build(HTML.replace("2026/01/02/p.html", "2026/01/0%d/p%d.html" % (i, i)), "p.html") for i in (3, 4)]
            for sk in skels:
                d = os.path.join(root, "_narration", *publish.url_key(sk).split("/"))
                keys = []
                for s in sk.sections:
                    write_md(os.path.join(d, s.id + ".md"), {"section": s.id, "source": s.hash, "body": "x"}, "Script %s." % s.id)
                    keys.append(voice.section_key("Script %s." % s.id, "cedar", voice.DEFAULT_TTS_MODEL))
                cache = os.path.join(root, "_audio", "cache"); os.makedirs(cache, exist_ok=True)
                for k in keys:
                    with open(os.path.join(cache, k + ".flac"), "wb") as f:
                        f.write(b"flac")
                    with open(os.path.join(cache, k + ".json"), "w") as f:
                        json.dump({"key": k, "duration": 1.0}, f)
                mp3, js = voice.page_paths(sk, os.path.join(root, "_audio")); os.makedirs(os.path.dirname(mp3), exist_ok=True)
                with open(mp3, "wb") as f:
                    f.write(b"mp3")
                with open(js, "w") as f:
                    json.dump({"url": sk.url, "title": "P", "lang": "en", "page_key": voice.page_key(keys), "audio": "p.mp3",
                               "duration": 2.0, "bytes": 3, "voice": "cedar", "model": voice.DEFAULT_TTS_MODEL, "audio_version": voice.AUDIO_VERSION,
                               "skeleton_hash": sk.hash, "sections": [], "chapters": []}, f)
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda sk: pub.publish_post(sk), skels))
            self.assertTrue(all(r is not None for r in results))
            self.assertEqual(sorted(k for k in store.objects if k.endswith("p3.mp3") or k.endswith("p4.mp3")),
                             ["2026/01/03/p3.mp3", "2026/01/04/p4.mp3"])
            path = pub.write_feed()
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read().count("<item>"), 2)
