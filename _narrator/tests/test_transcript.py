"""transcript.py — the scripts' sentences, timed by the section cache's part timings."""
import unittest

from _narrator import transcript, voice

REALTIME = voice.DEFAULT_TTS_MODEL


def meta(body: str, timings: list, model: str = REALTIME) -> dict:
    """A section cache record as voice.ensure_section writes it, for pieces at `timings`."""
    pieces = voice.chunks(voice.spoken_text(body, model))
    assert len(pieces) == len(timings)
    return {"voice": "cedar", "model": model,
            "parts": [{"chars": len(text), "start": start, "duration": duration}
                      for (text, _gap), (start, duration) in zip(pieces, timings)]}


class Cues(unittest.TestCase):
    def test_a_paragraph_starts_where_its_recording_does(self):
        body = "One two.\nThree four five six.\n\nSeven."
        cues = transcript.section_cues(10.0, body, meta(body, [(0.0, 4.0), (4.6, 2.0)]))
        self.assertEqual([c[2] for c in cues], ["One two.", "Three four five six.", "Seven."])
        # the first paragraph's two sentences share its 4 s by length, each with its pause
        first, second = len("One two.") + transcript.PAUSE_CHARS, len("Three four five six.") + transcript.PAUSE_CHARS
        self.assertAlmostEqual(cues[0][0], 10.0)
        self.assertAlmostEqual(cues[0][1], 10.0 + 4.0 * first / (first + second))
        self.assertAlmostEqual(cues[1][1], 14.0)
        # the second paragraph starts on the second its recording starts
        self.assertEqual(cues[2][:2], (14.6, 16.6))

    def test_a_long_paragraph_is_timed_piece_by_piece(self):
        sentence = "This sentence is long enough to count %d."
        body = " ".join(sentence % i for i in range(150))
        pieces = voice.chunks(voice.spoken_text(body, REALTIME))
        self.assertGreater(len(pieces), 1)
        timings = [(i * 100.0, 90.0) for i in range(len(pieces))]
        cues = transcript.section_cues(0.0, body, meta(body, timings))
        self.assertEqual(len(cues), 150)
        starts = {round(c[0], 6) for c in cues}
        for start, _ in timings:                       # every piece starts a cue on the second
            self.assertIn(start, starts)

    def test_the_written_label_is_shown_and_the_spoken_one_timed(self):
        body = "Theorem 2.1.18. Every compact set is closed."
        spoken = voice.spoken_text(body, REALTIME)
        self.assertNotEqual(spoken, body)              # the engine was given the label in words
        cues = transcript.section_cues(0.0, body, meta(body, [(0.0, 5.0)]))
        self.assertEqual([c[2] for c in cues], ["Theorem 2.1.18.", "Every compact set is closed."])

    def test_a_recording_of_other_text_is_refused(self):
        body = "One. Two."
        recorded = meta("One. Two. Three.", [(0.0, 3.0)])
        with self.assertRaises(transcript.TranscriptError):
            transcript.section_cues(0.0, body, recorded)
        with self.assertRaises(transcript.TranscriptError):
            transcript.section_cues(0.0, body, {"model": REALTIME, "parts": []})
        two = meta("One.\n\nTwo.", [(0.0, 1.0), (1.6, 1.0)])
        with self.assertRaises(transcript.TranscriptError):
            transcript.section_cues(0.0, body, two)    # one paragraph written, two recorded


class File(unittest.TestCase):
    def test_vtt(self):
        a, b = "A & B < C.", "Next."
        text = transcript.vtt("abc123", [(0.0, a, meta(a, [(0.0, 2.0)])),
                                         (3725.5, b, meta(b, [(0.0, 1.25)]))])
        self.assertTrue(text.startswith("WEBVTT\n\nNOTE page abc123, transcript v%d\n\n" % transcript.VERSION))
        self.assertIn("00:00:00.000 --> 00:00:02.000\nA &amp; B &lt; C.\n", text)
        self.assertIn("01:02:05.500 --> 01:02:06.750\nNext.\n", text)
        self.assertEqual(transcript.stamp(text), ("abc123", transcript.VERSION))
        self.assertIsNone(transcript.stamp("WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nx\n"))


if __name__ == "__main__":
    unittest.main()
