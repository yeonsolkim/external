"""
Pins the skeleton. The skeleton is a cache-key dimension: if its output changes for
unchanged HTML, every recording downstream is regenerated (and paid for). The golden
hash below is the live "2.2. Compact Sets" page as fetched on 2026-09-15; change it only
on purpose, with a skeleton version bump, and stamp the scripts in _narration/ that are
current with the new hashes (README.md, Stage 1), or every one of them is written again.

    python3 -m unittest _narrator.tests.test_skeleton
"""
import os
import unittest

from _narrator.skeleton import build, glossary_source, layout_free

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "compact-sets.html")
GOLDEN_DOC_HASH = "42afca76bff70dce8873a187cf61e3fc0de00fb606f89f4545f7aec6ee96e3e9"
GOLDEN_THEOREM_2_2_3 = "11c922764caf8b52198e1a632c5e58b952bbb3b211239bde4b1c7db8cc0a709b"


def wrap(body: str) -> str:
    return ('<html lang="en"><head><link rel="canonical" href="https://x.test/p.html"></head>'
            '<body><article class="post"><h1 class="post-title">T</h1>'
            '<div class="post-body">%s</div></article></body></html>' % body)


class CompactSets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(FIXTURE, encoding="utf-8") as handle:
            cls.skel = build(handle.read(), FIXTURE)

    def test_golden(self):
        s = self.skel
        self.assertEqual(s.hash, GOLDEN_DOC_HASH)
        self.assertEqual(len(s.sections), 33)
        self.assertEqual(sum(1 for x in s.sections if not x.skip), 32)
        self.assertEqual((s.math, s.words), (351, 3726))
        self.assertEqual(s.sections[4].hash, GOLDEN_THEOREM_2_2_3)

    def test_document_fields(self):
        s = self.skel
        self.assertEqual(s.url, "/2026/07/30/2.-Compact-Sets.html")
        self.assertEqual(s.title, "2.2. Compact Sets")
        self.assertEqual((s.lang, s.scope), ("en", "introduction-to-analysis"))
        self.assertEqual((s.published, s.modified), ("2026-07-30", "2026-09-12"))

    def test_sections(self):
        ids = [x.id for x in self.skel.sections]
        self.assertEqual(ids[:5], ["introduction", "definition-2-2-1", "prose-after-definition-2-2-1",
                                   "definition-2-2-2", "theorem-2-2-3"])
        self.assertEqual(ids[-1], "references")
        self.assertEqual(self.skel.sections[-1].skip, "reference list")
        named = {x.id: x for x in self.skel.sections}
        self.assertEqual(named["theorem-2-2-20"].title, "Theorem 2.2.20 (Heine–Borel theorem)")
        self.assertEqual(named["theorem-2-2-20"].name, "Heine–Borel theorem")
        self.assertTrue(named["theorem-2-2-20"].has_proof)
        self.assertFalse(named["definition-2-2-19"].has_proof)

    def test_math_numbering_restarts_per_section(self):
        for section in self.skel.sections:
            if section.math:
                self.assertIn("[MATH 1; ", section.text)

    def test_qed_forms(self):
        named = {x.id: x for x in self.skel.sections}
        # inline <span class="qed"> at the end of a proof paragraph
        self.assertTrue(named["theorem-2-2-3"].text.rstrip().endswith("[END PROOF]") or
                        "[MATH 44; TeX] M [/MATH]. [END PROOF]" in named["theorem-2-2-3"].text)
        # \tag*{\(\square\)} inside a display equation: tag stripped, cue after the block
        text = named["corollary-2-2-12"].text
        self.assertNotIn("\\tag*", text)
        self.assertIn("\\varnothing. [/MATH] [END PROOF]", text)
        # a display tag that is a real label survives
        self.assertIn("\\tag{$\\ast$}", named["theorem-2-2-3"].text)

    def test_punctuation_leaves_the_math(self):
        named = {x.id: x for x in self.skel.sections}
        text = named["definition-2-2-1"].text
        self.assertIn("[MATH 2; TeX] A\\subseteq M [/MATH]. A collection", text)      # `\(A\subseteq M.\)`
        self.assertIn("[MATH 13; TeX] A [/MATH].", text)                               # `\(A\).`
        self.assertIn("[MATH 22; TeX] k [/MATH]-cell", named["theorem-2-2-20"].text)   # `\(k\)-cell`

    def test_list(self):
        text = {x.id: x for x in self.skel.sections}["theorem-2-2-16"].text
        self.assertIn("\n(1) [MATH 27; TeX] I\\supseteq I_1", text)
        self.assertIn("\n(3) if [MATH 30; TeX]", text)

    def test_transitional_prose_is_its_own_section(self):
        named = {x.id: x for x in self.skel.sections}
        # after a proof: everything past the QED
        self.assertTrue(named["theorem-2-2-3"].text.endswith("[END PROOF]"))
        self.assertTrue(named["prose-after-theorem-2-2-3"].text.startswith("Thus compactness is intrinsic"))
        self.assertEqual(named["prose-after-theorem-2-2-3"].kind, "prose")
        # a display equation's QED counts as the proof's end
        self.assertTrue(named["prose-after-corollary-2-2-12"].text.startswith("This result assumes"))
        # without a proof: a paragraph that finishes a display stays; a new sentence leaves
        self.assertIn("is called a finite subcover", named["definition-2-2-1"].text)
        self.assertTrue(named["prose-after-definition-2-2-1"].text.startswith("Since openness depends"))
        # lowercase continuation stays with the statement
        self.assertTrue(named["definition-2-2-19"].text.endswith("[MATH 6; TeX] x,y\\in A [/MATH]."))
        self.assertNotIn("prose-after-definition-2-2-19", named)
        self.assertEqual(sum(1 for x in self.skel.sections if x.kind == "prose"), 11)

    def test_glossary_source_excludes_skipped(self):
        self.assertNotIn("Rudin", glossary_source(self.skel))


class Synthetic(unittest.TestCase):
    def test_bare_delimiters(self):
        skel = build(wrap("<p>Let \\(x\\) and $y$ with $$a=b$$ and \\[c=d\\] and a \\$5 note.</p>"))
        text = skel.sections[0].text
        self.assertIn("[MATH 1; TeX] x [/MATH]", text)
        self.assertIn("[MATH 2; TeX] y [/MATH]", text)
        self.assertIn("[MATH 3; TeX display] a=b [/MATH]", text)
        self.assertIn("[MATH 4; TeX display] c=d [/MATH]", text)
        self.assertIn("a $5 note", text)

    def test_unnumbered_environment_and_heading(self):
        skel = build(wrap('<h2 id="intro">Intro</h2><p>Hi.</p><p><strong>Remark.</strong> One.</p>'
                          '<p><strong>Remark.</strong> Two.</p><h2 id="references">References</h2><ol><li>x</li></ol>'))
        self.assertEqual([s.id for s in skel.sections], ["intro", "remark-1", "remark-2", "references"])
        self.assertEqual(skel.sections[0].anchor, "intro")
        self.assertEqual(skel.sections[0].text, "Intro\n\nHi.")

    def test_statement_paragraph_before_proof_stays(self):
        skel = build(wrap("<p><strong>Theorem 1.</strong> A.</p><p>Here B.</p><p><em>Proof.</em> C."
                          '<span data-environment-end="proof"></span></p><p>Next.</p>'))
        self.assertEqual([s.id for s in skel.sections], ["theorem-1", "prose-after-theorem-1"])
        self.assertIn("Here B.", skel.sections[0].text)
        self.assertEqual(skel.sections[1].text, "Next.")
        self.assertEqual(skel.sections[1].title, "Next.")

    def test_bold_that_is_not_an_environment(self):
        skel = build(wrap("<p><strong>Warning</strong> this is bold prose.</p>"))
        self.assertEqual([s.id for s in skel.sections], ["introduction"])

    def test_omissions(self):
        skel = build(wrap("<table><tr><td>1</td></tr></table><pre>a\nb\nc\nd\ne</pre>"
                          '<figure><img alt="A cat"></figure><div class="footnotes"><p>fn</p></div>'))
        self.assertEqual(skel.sections[0].text, "[FIGURE: A cat]")
        self.assertEqual(skel.warnings, ["code block omitted", "figure narrated as its caption only", "footnotes omitted", "table omitted"])

    def test_a_diagram_is_its_name(self):
        svg = '<figure class="commutative-diagram"><svg role="img"%s><text>A</text></svg></figure>'
        named = build(wrap(svg % ' aria-label="Hasse diagram"')).sections[0]
        titled = build(wrap((svg % "").replace("<text>", "<title>Hasse diagram</title><text>"))).sections[0]
        self.assertEqual(named.text, "[DIAGRAM: Hasse diagram]")
        self.assertEqual(named.hash, titled.hash)   # pages built before the name was an aria-label
        self.assertEqual(build(wrap(svg % "")).sections[0].text, "[DIAGRAM]")

    def test_nbsp_and_nfc_are_normalised(self):
        a = build(wrap("<p>café au lait</p>")).sections[0]
        b = build(wrap("<p>café au   lait</p>")).sections[0]
        self.assertEqual(a.hash, b.hash)

    def test_the_layout_of_a_formula_is_not_in_the_hash(self):
        # scripts/format_math.py lays the posts' TeX out; that must not cost a recording.
        for typed, laid_out in [("a^n+b_1", "a^{n} + b_{1}"), ("\\mathcal P(X)", "\\mathcal{P}(X)"),
                                ("\\frac12x", "\\frac{1}{2}x"), ("x^\\mathrm{T}", "x^{\\mathrm{T}}"),
                                ("f\\colon X\\to Y.", "f\\colon X \\to Y."), ("\\sqrt[n]a", "\\sqrt[n]{a}")]:
            before, after = (build(wrap("<p>Let \\(%s\\) be.</p>\\[\n%s\n\\]" % (tex, tex))).sections[0]
                             for tex in (typed, laid_out))
            self.assertEqual(before.hash, after.hash, typed)
            self.assertNotEqual(before.text, after.text)   # the script is written from the TeX as it stands

    def test_what_a_formula_says_is_in_the_hash(self):
        for one, other in [("a^{n+1}", "a^n+1"), ("a^{12}", "a^12"), ("\\alpha b", "\\alphab"), ("xy", "yx"),
                           ("\\text{if one}", "\\text{ifone}"), ("\\frac1{23}", "\\frac12 3"), ("{ab}^2", "ab^2")]:
            self.assertNotEqual(layout_free(one), layout_free(other), one)

    def test_layout_free_takes_broken_tex(self):
        for tex in ("a^", "{a", "a}", "x^\\mathrm", "\\text{a", "\\", "^{", "x_\\frac1"):
            self.assertIsInstance(layout_free(tex), str)

    def test_not_a_post(self):
        from _narrator.skeleton import SkeletonError
        with self.assertRaises(SkeletonError):
            build("<html><body><p>hi</p></body></html>")


if __name__ == "__main__":
    unittest.main()


class NumberedLabels(unittest.TestCase):
    BODY = ('<p><strong>1. Trials.</strong> An outcome is a result.</p><p>More on trials.</p>'
            '<p><strong>2. Addition rule.</strong> Two events.</p><p><strong>Theorem 1.2.</strong> Stated.</p>')

    def test_sections_by_number(self):
        skel = build(wrap(self.BODY))
        self.assertEqual([s.id for s in skel.sections], ["numbered-1", "numbered-2", "theorem-1-2"])
        self.assertEqual([s.title for s in skel.sections], ["1. Trials", "2. Addition rule", "Theorem 1.2"])
        self.assertEqual(skel.sections[0].kind, "numbered")
        self.assertIsNone(skel.sections[0].anchor)          # main.js gives these no id
        self.assertIn("More on trials.", skel.sections[0].text)   # runs until the next number, no prose split

    def test_every_domain_sections_by_number(self):
        html = wrap(self.BODY).replace('<div class="post-body">', '<div class="post-body" data-post-domain="english">')
        skel = build(html)
        self.assertEqual([s.id for s in skel.sections], ["numbered-1", "numbered-2", "theorem-1-2"])


class StructuredTree(unittest.TestCase):
    """The pages built by _plugins/document_structure.rb — a tree, not a guess."""

    @classmethod
    def setUpClass(cls):
        cls.compact = cls.load("compact-sets-structured")
        cls.categorical = cls.load("categorical-viewpoint")

    @staticmethod
    def load(name):
        path = os.path.join(os.path.dirname(__file__), "fixtures", name + ".html")
        with open(path, encoding="utf-8") as handle:
            return build(handle.read(), path)

    def test_golden(self):
        self.assertEqual(self.compact.hash, "d6fdc3e2ff3aba1008fda560f9fe4014a1588e48a4728605be5eaeadce381e0d")
        self.assertEqual((len(self.compact.sections), self.compact.math, self.compact.words), (47, 351, 3723))
        self.assertEqual(self.categorical.hash, "23b1c20796a3c1bbee00f7bcf485f1630d75156a15429ff71fe4fd632a02e859")

    def test_statement_and_proof_are_separate_and_linked(self):
        named = {s.id: s for s in self.compact.sections}
        theorem, proof = named["theorem-2-2-3"], named["proof-theorem-2-2-3"]
        self.assertEqual(proof.proves, "theorem-2-2-3")
        self.assertTrue(theorem.has_proof)
        self.assertTrue(theorem.text.rstrip().endswith("compact in [MATH 6; TeX] N [/MATH]."))
        self.assertTrue(proof.text.startswith("Proof."))
        self.assertTrue(proof.text.rstrip().endswith("[END PROOF]"))
        # the order is the order it is read in
        ids = [s.id for s in self.compact.sections]
        self.assertLess(ids.index("theorem-2-2-3"), ids.index("proof-theorem-2-2-3"))
        self.assertLess(ids.index("proof-theorem-2-2-3"), ids.index("prose-after-proof-theorem-2-2-3"))

    def test_nesting(self):
        named = {s.id: s for s in self.categorical.sections}
        self.assertEqual([s.id for s in self.categorical.sections],
                         ["sec-1", "sec-2", "sec-3", "proposition-1", "sec-4", "references"])
        self.assertEqual(named["proposition-1"].parent, "sec-3")
        self.assertIsNone(named["sec-3"].parent)
        self.assertEqual(named["sec-3"].title, "3. Surjectivity and injectivity")
        self.assertEqual(named["sec-3"].kind, "subsection")
        # a unit's own text is its own section, and stops where the child begins
        self.assertIn("called the inverse of", named["sec-3"].text)
        self.assertNotIn("Proposition 1.", named["sec-3"].text)

    def test_a_name_inside_the_label_reads_as_one_after_it(self):
        # `**Theorem 2.2.20 (Heine–Borel theorem).**` and `**Theorem 2.2.20** (Heine–Borel
        # theorem).` must give the same section, text and hash, so moving a name into the
        # label regenerates no recording.
        unit = ('<section data-doc="theorem" data-environment-kind="Theorem" data-number="2.2.20" '
                'data-name="Heine–Borel theorem" id="unit-theorem-2-2-20" aria-labelledby="theorem-2-2-20">'
                '<p>%s Let A be a subset.</p></section>')
        after = build(wrap(unit % (
            '<strong id="theorem-2-2-20" class="math-label-anchor">Theorem 2.2.20</strong> (Heine–Borel theorem).')))
        inside = build(wrap(unit % (
            '<strong id="theorem-2-2-20" class="math-label-anchor">Theorem 2.2.20 '
            '<span class="math-statement-name">(Heine–Borel theorem)</span>.</strong>')))
        before, now = after.sections[0], inside.sections[0]
        self.assertEqual(now.title, "Theorem 2.2.20 (Heine–Borel theorem)")
        self.assertEqual((now.title, now.text, now.hash), (before.title, before.text, before.hash))

    def test_a_run_in_heading_is_a_titled_part(self):
        skel = build(wrap(
            '<p><strong id="example-1">Example 1.</strong> An example.</p>'
            '<section class="doc-section doc-section--run-in semantic-unit" data-doc="paragraph" '
            'data-title="Span as the smallest containing subspace" id="unit-par-span">'
            '<p><strong id="par-span" role="heading" aria-level="2">Span as the smallest containing subspace.</strong> '
            'The next theorem.</p>'
            '<section data-doc="theorem" data-environment-kind="Theorem" data-number="1.3.7" '
            'id="unit-theorem-1-3-7" aria-labelledby="theorem-1-3-7">'
            '<p><strong id="theorem-1-3-7">Theorem 1.3.7.</strong> A statement.</p></section></section>'))
        named = {s.id: s for s in skel.sections}
        self.assertEqual(named["par-span"].kind, "paragraph")
        self.assertEqual(named["par-span"].title, "Span as the smallest containing subspace")
        self.assertEqual(named["par-span"].anchor, "par-span")
        self.assertEqual(named["theorem-1-3-7"].parent, "par-span")
        self.assertIn("The next theorem.", named["par-span"].text)

    def test_anchors_exist_in_the_page(self):
        with open(os.path.join(os.path.dirname(__file__), "fixtures", "categorical-viewpoint.html"),
                  encoding="utf-8") as handle:
            html = handle.read()
        for section in self.categorical.sections:
            if section.anchor:
                self.assertIn('id="%s"' % section.anchor, html, section.id)

    def test_references_are_kept_but_not_narrated(self):
        references = [s for s in self.categorical.sections if s.id == "references"][0]
        self.assertEqual(references.skip, "reference list")

    def test_exercises_and_their_solutions_are_kept_but_not_narrated(self):
        skel = build(wrap(
            '<section class="doc-section" data-doc="subsection" data-number="1" data-title="Groups" id="unit-sec-1">'
            '<p><strong id="sec-1">1. Groups.</strong> A group is a set.</p>'
            '<section data-doc="exercise" data-environment-kind="Exercise" data-number="1.1.1" '
            'id="unit-exercise-1-1-1" aria-labelledby="exercise-1-1-1">'
            '<p><strong id="exercise-1-1-1">Exercise 1.1.1.</strong> Show the identity is unique.</p></section>'
            '<section data-doc="proof" data-environment-kind="Solution" data-proves="exercise-1-1-1" '
            'id="unit-proof-exercise-1-1-1"><p><em id="proof-exercise-1-1-1">Solution.</em> Suppose.</p></section>'
            '<p>We now turn to subgroups.</p></section>'))
        skipped = {s.id: s.skip for s in skel.sections}
        self.assertEqual(skipped["exercise-1-1-1"], "exercise")
        self.assertEqual(skipped["proof-exercise-1-1-1"], "exercise")
        self.assertIsNone(skipped["sec-1"])
        self.assertIsNone(skipped["prose-after-proof-exercise-1-1-1"])
        self.assertNotIn("identity is unique", glossary_source(skel))
        self.assertEqual(skel.words, sum(s.words for s in skel.sections if not s.skip))

    def test_nothing_from_the_exercises_heading_on_is_narrated(self):
        skel = build(wrap(
            '<p>Intro.</p><p><strong id="theorem-1">Theorem 1.</strong> Stated.</p>'
            '<section class="doc-section doc-section--heading" data-doc="section" data-title="Exercises" '
            'id="unit-exercises"><h2 id="exercises">Exercises</h2>'
            '<section data-doc="exercise" data-environment-kind="Exercise" data-number="1" '
            'id="unit-exercise-1" aria-labelledby="exercise-1"><p><strong id="exercise-1">Exercise 1.</strong> Do.</p></section>'
            '<section data-doc="proof" data-environment-kind="Proof" data-proves="exercise-1" id="unit-proof-exercise-1">'
            '<p><em id="proof-exercise-1">Proof.</em> We prove a lemma.</p>'
            '<section data-doc="lemma" data-environment-kind="Lemma" id="unit-math-lemma-3" aria-labelledby="math-lemma-3">'
            '<p><strong id="math-lemma-3">Lemma.</strong> A claim.</p></section>'
            '<p>By the lemma, done.</p></section>'
            '<p>A closing remark on the exercises.</p></section>'
            '<section class="doc-section doc-section--heading" data-doc="section" data-title="Notes" id="unit-notes">'
            '<h2 id="notes">Notes</h2><p>Afterwards.</p></section>'))
        narrated = [s.id for s in skel.sections if not s.skip]
        self.assertEqual(narrated, ["introduction"])
        self.assertTrue(all(s.skip == "exercises" for s in skel.sections if s.id not in ("introduction",)))
        self.assertNotIn("closing remark", glossary_source(skel))

    def test_a_page_without_the_plugin_still_parses(self):
        # the legacy fixture is the same post as deployed before the plugin existed
        self.assertEqual(len(CompactSets.skel.sections), 33)
