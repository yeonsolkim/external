"""The script lint and the one retry it earns — no network. `python3 -m unittest _narrator.tests.test_lint`"""
import json
import os
import tempfile
import unittest

from _narrator import lint, llm
from _narrator import script as stage2
from _narrator.tests.test_script import skel


class Problems(unittest.TestCase):
    def test_a_clean_script(self):
        self.assertEqual(lint.problems(
            "n factorial equals n times the quantity n minus one, and so on, down to two times one."), [])

    def test_spoken_typography(self):
        for text in ("times dot dot dot, times two", "open parenthesis x", "x comma y",
                     "the vertical bar", "a backslash"):
            self.assertTrue(lint.problems(text), text)

    def test_tex_left_in_the_script(self):
        for text in (r"the set \mathbb R", "x_i", "x^2", "the family {U}", "$x$"):
            self.assertTrue(lint.problems(text), text)

    def test_a_paragraph_that_stops_inside_a_sentence(self):
        found = lint.problems("The factorial of n is defined by\n\nn factorial equals one.")
        self.assertEqual(len(found), 1)
        self.assertIn("paragraph ends inside a sentence", found[0])
        for fine in ('He said "one."\n\nTwo.', "Two (three.)\n\nFour.", "Is it?\n\nYes!\n\nThe end"):
            self.assertEqual(lint.problems(fine), [], fine)

    def test_ordinary_words_are_not_marks(self):
        # "par", "bar", "brace yourself" … only the phrases lecturers must not say are caught.
        self.assertEqual(lint.problems("On a par with the bar exam, the barrier holds."), [])

    def test_a_term_said_again_for_its_notation(self):
        for text in (
                "If every entry equals zero, the matrix is called the zero matrix, denoted by the zero matrix.",
                "The closure of A in M is the set of all closure points of A, denoted by the closure of A.",
                "The interior of A denotes the interior of A in M, the set of all interior points of A in M.",
                "The open ball of radius r centered at a is the set, the open ball of radius r about a, defined "
                "by the open ball of radius r about a equals the set of all x in M such that d of x and a is less than r.",
                "Note that the zero subspace is a subspace; it is called the zero subspace of V.",
                "The set closure of S is called the closure of S."):
            found = lint.problems(text)
            self.assertEqual(len(found), 1, text)
            self.assertIn("term said again for its notation", found[0])

    def test_the_notation_said_as_written(self):
        for text in (
                "If every entry equals zero, the matrix is called the zero matrix, denoted by capital O.",
                "The closure of A in M is the set of all closure points of A, denoted by A bar.",
                "Int A denotes the interior of A in M, the set of all interior points of A in M.",
                # A notation repeated on purpose: only the names of marks repeat.
                "The closed ball of radius r centered at a is the set B bar r of a, defined by B bar r of a "
                "equals the set of all x in M such that d of x and a is at most r.",
                # Words that meet across a comma ("n, the factorial") are not a repetition.
                "For a positive integer n, the factorial of n is defined by n factorial equals n times the "
                "quantity n minus one, and so on, down to two times one.",
                "If W one intersect W two equals the zero subspace, then the sum of W one and W two is called "
                "the direct sum, which is denoted by W one direct sum W two."):
            self.assertEqual(lint.problems(text), [], text)

    def test_accepted_repetitions(self):
        for text in (
                "Two functions f and g are equal if f of x equals g of x for all x in S, and the zero function "
                "is defined by the zero function of x equals zero for all x in S.",
                "If S is nonempty, the span of S is the set span of S, defined by span of S equals the set of "
                "all v in V such that v is a linear combination of the vectors in S."):
            self.assertEqual(lint.problems(text), [], text)

    def test_a_role_word_for_the_symbol_a_clause_introduces(self):
        # Proposition 1.2.3 of 1.2 Duality and Local Properties of Sets went out read this way.
        for text in (
                "Let X with topology T be a topological space, and let the closed sets C be the collection "
                "of all closed subsets of X.",
                "Let the sequence x n be a sequence in a metric space M.",
                "Let the sequence x n and the sequence y n be sequences in R.",
                "Let the family U i, for i in I, be a cover of A whose elements are open in N.",
                "Let the family S i indexed by I be any collection of elements of the collection C.",
                "let the collection C denote the collection of all closed subsets of X."):
            found = lint.problems(text)
            self.assertEqual(len(found), 1, text)
            self.assertIn("role word", found[0])
            self.assertIn("said for the symbol its clause introduces", found[0])

    def test_the_symbol_said_bare_where_its_clause_gives_the_role(self):
        for text in (
                "Let X with topology T be a topological space, and let C be the collection of all closed "
                "subsets of X.",
                "Let x n be a sequence in a metric space M.",
                "Let U i, for i in I, be a cover of A whose elements are open in N.",
                # The role word says what the predicate does not.
                "Let the sequence x n be convergent, and let the family U i, for i in I, be open in X.",
                # The reading of a notation, not a role word and a symbol.
                "Let the ball of radius r about x, be an open ball of x.",
                "Let the cardinality of I be a positive integer n.",
                # A capital is a symbol, not an article; "a" before a symbol is the symbol.
                "Let A be a nonempty subset of M, and let a i and b i be reals."):
            self.assertEqual(lint.problems(text), [], text)

    def test_a_glossary_names_a_styled_letter_by_the_letter(self):
        bad = ("\\mathcal T — the topology T (the collection of open sets; say role word where the set "
               "variable T also occurs)\n"
               "\\mathcal C — the closed sets C (the collection of closed subsets; say role word where needed)\n"
               "\\mathcal C_X — the closed sets of X (closed subsets of the space X)\n"
               "\\mathfrak X — the structure X (the poset structure)")
        found = lint.glossary_problems(bad)
        self.assertEqual(len(found), 4)
        self.assertIn('the name is the letter ("C")', found[1])
        good = ("\\mathcal T — T (a topology; say \"the topology T\" where the set T could be meant)\n"
                "\\mathcal{T}' — T prime (a second topology)\n"
                "\\mathcal C_S — C sub S (closed sets containing S)\n"
                "\\mathbf x_n — x n (a point of R k)\n"
                "\\mathbf 0 — zero function (the zero element)\n"
                "\\mathbb R — real numbers\n"
                "\\mathcal P(X) — the power set of X\n"
                "\\mathfrak X^\\partial — the dual structure X (the dual poset)\n"
                "\\operatorname{cl}S — the closure of S (notation introduced; in the defining sentence, say "
                "“cl S”)")
        self.assertEqual(lint.glossary_problems(good), [])

    def test_the_tree_checks_glossaries_by_their_own_rule_and_skips_drafts(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in (("a.md", "x comma y"), ("glossary.md", r"\mathcal U — U"),
                               ("a.new.md", "x comma y"), ("b.md", "clean")):
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as handle:
                    handle.write("---\nsection: s\n---\n\n" + body + "\n")
            found = lint.check_tree(tmp)
            self.assertEqual([os.path.basename(p) for p, _ in found], ["a.md"])
            with open(os.path.join(tmp, "glossary.md"), "w", encoding="utf-8") as handle:
                handle.write("---\ndocument: d\n---\n\n\\mathcal U — the cover U (a cover)\n")
            found = lint.check_tree(tmp)
            self.assertEqual(sorted(os.path.basename(p) for p, _ in found), ["a.md", "glossary.md"])

    def test_the_tree_skips_scripts_the_index_no_longer_lists(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("sec-4.md", "numbered-4.md"):
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as handle:
                    handle.write("---\nsection: s\n---\n\nx comma y\n")
            with open(os.path.join(tmp, "index.json"), "w", encoding="utf-8") as handle:
                json.dump({"sections": [{"id": "sec-4", "file": "sec-4.md"}]}, handle)
            self.assertEqual([os.path.basename(p) for p, _ in lint.check_tree(tmp)], ["sec-4.md"])


class Retry(unittest.TestCase):
    def setUp(self):
        self.real_chat = llm.chat
        self.calls = []

    def tearDown(self):
        llm.chat = self.real_chat

    def run_with(self, replies, glossaries=("", "")):
        """replies = (first draft, retry draft) for every section; glossaries the same for the
        glossary. The glossary written is in self.glossary."""
        def fake(system, user, **kwargs):
            self.calls.append(user)
            if system.startswith("You are preparing the NOTATION GLOSSARY"):
                return glossaries[1] if "YOUR PREVIOUS GLOSSARY" in user else glossaries[0]
            return replies[1] if "YOUR PREVIOUS DRAFT" in user else replies[0]
        llm.chat = fake
        with tempfile.TemporaryDirectory() as tmp:
            stage2.run(skel(), tmp, model="m", workers=1, log=lambda *_: None)
            scripts = {}
            for name in os.listdir(tmp):
                if name.endswith(".md") and name != "glossary.md":
                    scripts[name] = stage2.read_md(os.path.join(tmp, name))[1].strip()
            self.glossary = stage2.read_md(os.path.join(tmp, "glossary.md"))[1].strip()
        return scripts

    def lecture_calls(self):
        return [c for c in self.calls if "SECTION" in c]

    def test_a_clean_draft_is_kept_without_a_retry(self):
        scripts = self.run_with(["Clean text."])
        self.assertTrue(all(body == "Clean text." for body in scripts.values()))
        self.assertTrue(all("YOUR PREVIOUS DRAFT" not in c for c in self.lecture_calls()))

    def test_a_slip_is_retried_once_and_the_better_draft_kept(self):
        scripts = self.run_with(["x comma y.", "x and y."])
        self.assertIn("x and y.", scripts.values())
        retries = [c for c in self.lecture_calls() if "YOUR PREVIOUS DRAFT" in c]
        self.assertEqual(len(retries), 2)             # one per section, never more
        self.assertIn('"comma"', retries[0])

    def test_a_retry_that_is_no_better_is_dropped(self):
        scripts = self.run_with(["x comma y.", "x comma y comma z."])
        self.assertIn("x comma y.", scripts.values())

    def test_a_term_said_again_is_retried(self):
        scripts = self.run_with(["The matrix is called the zero matrix, denoted by the zero matrix.",
                                 "The matrix is called the zero matrix, denoted by capital O."])
        self.assertIn("The matrix is called the zero matrix, denoted by capital O.", scripts.values())
        retries = [c for c in self.lecture_calls() if "YOUR PREVIOUS DRAFT" in c]
        self.assertIn("term said again for its notation", retries[0])
        self.assertIn("the notation is said as written", retries[0])

    def test_a_role_word_for_an_introduced_symbol_is_retried(self):
        scripts = self.run_with(["Let the closed sets C be the collection of all closed subsets of X.",
                                 "Let C be the collection of all closed subsets of X."])
        self.assertIn("Let C be the collection of all closed subsets of X.", scripts.values())
        retries = [c for c in self.lecture_calls() if "YOUR PREVIOUS DRAFT" in c]
        self.assertIn('role word "closed sets"', retries[0])
        self.assertIn("is said bare, without a role word", retries[0])

    def glossary_calls(self):
        return [c for c in self.calls if c.startswith("DOCUMENT") and "SECTION" not in c]

    def test_a_glossary_that_names_a_letter_by_its_role_is_retried_once(self):
        bad = "\\mathcal C — the closed sets C (the collection of closed subsets)"
        good = "\\mathcal C — C (the collection of closed subsets; say \"the closed sets C\" against the map c)"
        self.run_with(["Clean text."], glossaries=(bad, good))
        self.assertEqual(self.glossary, good)
        self.assertEqual(len(self.glossary_calls()), 2)
        self.assertIn("styled letter named by its role", self.glossary_calls()[1])

    def test_a_clean_glossary_is_kept_without_a_retry(self):
        good = "\\mathcal U — U (a cover)"
        self.run_with(["Clean text."], glossaries=(good, "never asked for"))
        self.assertEqual(self.glossary, good)
        self.assertEqual(len(self.glossary_calls()), 1)

    def test_a_glossary_retry_that_is_no_better_is_dropped(self):
        bad = "\\mathcal C — the closed sets C (the collection of closed subsets)"
        worse = bad + "\n\\mathcal T — the topology T (a topology)"
        self.run_with(["Clean text."], glossaries=(bad, worse))
        self.assertEqual(self.glossary, bad)


if __name__ == "__main__":
    unittest.main()
