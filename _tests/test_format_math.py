"""
Tests for scripts/format_math.py: the layout it sets, and what it must leave alone.

    python3 -m unittest discover -s _tests -p 'test_*.py'
"""
import contextlib
import io
import os
import random
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import format_math  # noqa: E402
from format_math import format_text, signature  # noqa: E402


def inline(tex):
    return format_text("$%s$" % tex).text[1:-1]


def display(text):
    return format_text(text).text


class Inline(unittest.TestCase):
    def check(self, cases):
        for typed, laid_out in cases:
            with self.subTest(typed):
                self.assertEqual(inline(typed), laid_out)
                self.assertEqual(inline(laid_out), laid_out)  # a second run changes nothing

    def test_scripts_and_arguments_stand_in_braces(self):
        self.check([
            ("a^n", "a^{n}"), ("x_1", "x_{1}"), ("x_{n_k}", "x_{n_{k}}"), ("x^12", "x^{1}2"), (r"x^\ast_i", r"x^{\ast}_{i}"),
            (r"\mathbb Z^+", r"\mathbb{Z}^{+}"), (r"\mathcal P(X)", r"\mathcal{P}(X)"), (r"\hat0", r"\hat{0}"),
            (r"\frac12", r"\frac{1}{2}"), (r"\frac \varepsilon 2", r"\frac{\varepsilon}{2}"), (r"\sqrt[n]a", r"\sqrt[n]{a}"),
            (r"[\sigma]^\mathrm{A}_{\mathrm{B}}", r"[\sigma]^{\mathrm{A}}_{\mathrm{B}}"), (r"\operatorname {cl} S", r"\operatorname{cl} S"),
            ("f'_n", "f'_{n}"),
        ])

    def test_spaces_go_where_tex_sets_space(self):
        self.check([
            ("a+b", "a + b"), ("a=b", "a = b"), ("a<b", "a < b"), (r"x\in A\cap B", r"x \in A \cap B"), ("(V,W)", "(V, W)"),
            (r"f \colon X\to Y", r"f\colon X \to Y"), (r"\{x:x\in A\}", r"\{x : x \in A\}"), (r"x\,y", r"x\,y"),
            (r"\lbrace x : x\in A\rbrace", r"\lbrace x : x \in A \rbrace"), (r"x\not\le y", r"x \not\le y"), ("a := b", "a := b"),
            (r"C\mathbin{\dot\cup}D", r"C \mathbin{\dot{\cup}} D"), (r"x\mathrel Ry", r"x \mathrel{R} y"),
            (r"a\equiv b\pmod n", r"a \equiv b \pmod{n}"), ("( a + b )", "(a + b)"), ("a  +   b", "a + b"),
        ])

    def test_a_sign_is_no_operation(self):
        self.check([
            ("-x", "-x"), ("a=-b", "a = -b"), ("(-1)^n", "(-1)^{n}"), ("x^{-1}", "x^{-1}"), ("a+(-b)", "a + (-b)"),
            (r"x\to-\infty", r"x \to -\infty"), ("(x,-y)", "(x, -y)"), (r"(S,\cup, \cap)", r"(S, \cup, \cap)"), (r"(\ast)", r"(\ast)"),
            ("|-x|", "|-x|"), (r"\pm1", r"\pm 1"),
        ])

    def test_vertical_bars_pair(self):
        self.check([
            ("|x-y|<r", "|x - y| < r"), ("||x|-|y||", "||x| - |y||"), ("|x_i||y_j|", "|x_{i}||y_{j}|"), (r"\|x\|=1", r"\|x\| = 1"),
            (r"\{|S|:S\subseteq W\}", r"\{|S| : S \subseteq W\}"), ("f|_Z", "f|_{Z}"), ("P(A | B)", "P(A | B)"), ("P(A|B)", "P(A|B)"),
            (r"\{x | |x|<1\}", r"\{x | |x| < 1\}"),
        ])

    def test_operators_stand_apart_from_what_they_take(self):
        self.check([
            (r"\sum_{i\in I}x_i", r"\sum_{i \in I} x_{i}"), (r"a\sum_i b_i", r"a \sum_{i} b_{i}"), (r"\sup A", r"\sup A"), (r"\dim (V)", r"\dim(V)"),
            (r"\lim_{n\to\infty}(x_n+y_n)", r"\lim_{n \to \infty} (x_{n} + y_{n})"), (r"n\log n", r"n \log n"), (r"\sup {\{x_n\}}", r"\sup {\{x_{n}\}}"),
            (r"\forall x\in P\ (x\le x)", r"\forall x \in P \ (x \le x)"), ("x_1,\\dots,x_n", "x_{1}, \\dots, x_{n}"),
        ])

    def test_a_short_script_is_one_word(self):
        self.check([
            ("x_{n + 1}", "x_{n+1}"), (r"\sum_{k = 1}^{n}", r"\sum_{k=1}^{n}"), ("0_{V, W}", "0_{V,W}"), (r"x_{i\in I}", r"x_{i \in I}"),
            (r"c_{\sigma(b)+\tau(b)}", r"c_{\sigma(b) + \tau(b)}"), (r"x_{1\le i<j\le n}", r"x_{1 \le i < j \le n}"), ("2^{-n}", "2^{-n}"),
        ])

    def test_what_the_author_chose_stays(self):
        self.check([
            (r"\mathbf A \mathbf B", r"\mathbf{A} \mathbf{B}"), (r"\mathbf{A}\mathbf{B}", r"\mathbf{A}\mathbf{B}"), ("a_i b_j", "a_{i} b_{j}"),
            (r"y>0\text{ such that }y^n=x", r"y > 0 \text{ such that } y^{n} = x"), (r"\mathcal L\text{-structure}", r"\mathcal{L}\text{-structure}"),
            (r"\text{a  b}", r"\text{a  b}"), (r"[\tau]^{B}_A", r"[\tau]^{B}_{A}"), ("1 2", "1 2"), ("12", "12"), ("2 . x", "2 . x"),
            (r"\overline V^{\raise{-0.5em}{A}}", r"\overline{V}^{\raise{-0.5em}{A}}"), (r"\mymacro{a+b} c", r"\mymacro{a+b} c"),
        ])

    def test_braces_around_braces_go(self):
        self.check([
            (r"f \overset{{\mathrm{op}}}{\circ} g", r"f \overset{\mathrm{op}}{\circ} g"), (r"\mathcal{C}^{{\mathrm{op}}}", r"\mathcal{C}^{\mathrm{op}}"),
            ("x^{{-1}}", "x^{-1}"), ("x_{{{a}}}", "x_{a}"), ("{{x}}", "x"), (r"\frac{{a+b}}{ {c} }", r"\frac{a + b}{c}"), (r"\mathcal{{F}}", r"\mathcal{F}"),
            (r"\xrightarrow[{n}]{{f}}", r"\xrightarrow[n]{f}"), (r"\sqrt[{n}]{x}", r"\sqrt[n]{x}"), (r"\overset{{\text{def}}}{=}", r"\overset{\text{def}}{=}"),
        ])

    def test_braces_around_one_ordinary_symbol_go(self):
        self.check([
            (r"\inf {S}", r"\inf S"), ("{F}_n[x]", "F_{n}[x]"), (r"\limsup_n{x_n}", r"\limsup_{n} x_{n}"), ("1/{n^a}", "1/n^{a}"),
            (r"\lim_n {\frac1n}=0", r"\lim_{n} \frac{1}{n} = 0"), (r"\operatorname{diam}{\overline{E_k}}", r"\operatorname{diam} \overline{E_{k}}"),
            (r"X^{{\mathrm{op}}\times Y}", r"X^{\mathrm{op} \times Y}"), (r"\alpha{b}", r"\alpha b"), ("{a}{b}", "a b"), ("a.{3}", "a. 3"), ("{ x }", "x"),
            ("{{d}} {f_1}", "d {f_{1}}"),
        ])

    def test_braces_that_change_the_result_stay(self):
        for tex in ["a{=}b", "1{,}000", r"A/{\sim}", r"\sup {\{x_{n}\}}", "{a + b}", "{}_{a}", "{x_{1}}^{2}", r"{\sum_{n} a_{n}}", r"{\displaystyle x}",
                    r"\sqrt[{[x]}]{y}", r"\mymacro{{a}}", r"\bf {x}", r"\limsup {\log} x",
                    r"\partial {f_{1}}", "1/{A^{2}}", r"\mathrm{V} {\mathrm{A}_{1}}",  # a kern in TeX's fonts
                    r"{\overline{=}} b", r"{\frac{1}{2}} \log x", r"a = \displaystyle {b}", r"\boldsymbol{ {x_{1}}}'",  # MathJax
                    r"\frac{ {\sqrt[n]{x}}}{2}", "F_{ {x_{1}} y}",  # MathJax 3, LuaTeX
                    r"{\hat{\hat{x}}}'", r"\boxed{ {n \cdots}}", r"f'^{ {\log}}"]:  # amsmath, LaTeX
            with self.subTest(tex):
                self.assertEqual(inline(tex), tex)

    def test_two_braces_never_open_side_by_side(self):
        # {{ is Liquid's, which reads a display before MathJax does: \overset{{=}}{x} would leave the page.
        for typed, laid_out in [(r"\overset{{=}}{x}", r"\overset{ {=}}{x}"), ("x^{{a+b}c}", "x^{ {a + b}c}"), (r"\left\{{a+b}\right\}", r"\left\{ {a + b}\right\}"),
                                (r"\{{a+b}\}", r"\{ {a + b}\}"), ("{{a+b}c}", "{ {a + b}c}")]:
            with self.subTest(typed):
                self.assertEqual(display("$$%s$$" % typed), "$$ %s $$" % laid_out)
                self.assertEqual(display("$$ %s $$" % laid_out), "$$ %s $$" % laid_out)
        result = format_text(r"$$\foo a+% {{x}}$$")
        self.assertIn("Liquid", result.left[-1][1])

    def test_unreadable_formulas_stay_with_a_reason(self):
        for tex, reason in [("a^{b", "no } at the end"), ("a+b}", "belongs to nothing"), (r"\left(a+b", r"no \right at the end"), ("a^", "without its argument"),
                            (r"\def\a{b+c}\a", r"\def in a formula"), (r"\begin{foo}a+b\end{foo}", "the environment foo"), ("a+b % c", "a comment"),
                            (r"\hat\mathbf{x}", "an argument without braces")]:
            with self.subTest(tex):
                result = format_text("$%s$ and $x^2$" % tex)
                self.assertEqual(result.text, "$%s$ and $x^{2}$" % tex)
                self.assertEqual(len(result.left), 1)
                self.assertIn(reason, result.left[0][1])


class Display(unittest.TestCase):
    def check(self, typed, laid_out):
        self.assertEqual(display(typed), laid_out)
        self.assertEqual(display(laid_out), laid_out)

    def test_one_line(self):
        self.check("$$a+b$$", "$$ a + b $$")
        self.check("$$\na+b\n$$", "$$ a + b $$")
        self.check("$$ a+b$$ \n", "$$ a + b $$ \n")

    def test_rows_of_an_alignment(self):
        self.check("$$ \\begin{align} a&=b\\\\ &=c+d, \\end{align}$$", "$$\n\\begin{align}\n  a &= b \\\\\n  &= c + d,\n\\end{align}\n$$")
        self.check("$$\n\\begin{aligned}\nx\n\n&=  \ny\\\\[2pt]\n&+z.\\tag*{\\(\\square\\)}\n\\end{aligned}\n$$",
                   "$$\n\\begin{aligned}\n  x\n  &= y \\\\[2pt]\n  &+ z. \\tag*{\\(\\square\\)}\n\\end{aligned}\n$$")

    def test_columns_line_up(self):
        self.check("$$ c(t) =\n\\begin{cases}\n1 & \\text{if } t=0,\\\\\n-c(t) & \\text{if } t\\ne0.\n\\end{cases}\n$$",
                   "$$\nc(t) =\n\\begin{cases}\n  1     & \\text{if } t = 0, \\\\\n  -c(t) & \\text{if } t \\ne 0.\n\\end{cases}\n$$")

    def test_a_matrix_stays_on_its_line(self):
        self.check("$$\\begin{bmatrix}1&0\\\\0&1\\end{bmatrix}$$", "$$ \\begin{bmatrix} 1 & 0 \\\\ 0 & 1 \\end{bmatrix} $$")
        self.check("$$ A=\\begin{bmatrix}\n1&0\\\\0&1\n\\end{bmatrix}.$$", "$$\nA =\n\\begin{bmatrix}\n  1 & 0 \\\\\n  0 & 1\n\\end{bmatrix}.\n$$")

    def test_an_operator_opens_the_next_line(self):
        self.check("$$\n\\sum_i x_i\n=\n\\sum_j y_j\n+\nz.\n$$", "$$\n\\sum_{i} x_{i}\n= \\sum_{j} y_{j}\n+ z.\n$$")
        self.check("$$\nx =\ny\n$$", "$$ x = y $$")
        self.check("$$\nS=T\n\\quad \\text{and} \\quad\nU=W\n$$", "$$\nS = T\n\\quad \\text{and} \\quad\nU = W\n$$")

    def test_a_broken_fence_is_indented(self):
        self.check("$$\nS\n=\n\\left\\{\nx\n\\right\\}.\n$$", "$$\nS\n= \\left\\{\n  x\n\\right\\}.\n$$")

    def test_a_display_in_a_list_item_keeps_its_place(self):
        self.check("1. Item:\n\n   $$\n   a\n   =\n   b\n   +\n   c\n   $$\n2. Next $x^2$.\n",
                   "1. Item:\n\n   $$\n   a\n   = b + c\n   $$\n2. Next $x^{2}$.\n")  # "   + c" would be a nested list
        text = "1. Item:\n\n   $$\na\n\\quad b\n   $$\n"
        self.assertEqual(format_text(text).text, text)  # outside the item, as Markdown may read it
        self.assertEqual(len(format_text(text).left), 1)

    def test_no_line_looks_like_markdown(self):
        for typed in ("$$\nx\n>\ny\n$$", "$$\nx\n:\ny\n$$", "text\n$$\nx\n-\ny\n$$", "- a\n\n  $$\n  x\n  *\n  y\n  $$"):
            with self.subTest(typed):
                for line in display(typed).split("\n"):
                    if line.lstrip()[:1] in tuple("->:+*") and line != typed.split("\n")[0]:
                        self.fail(repr(line))

    def test_a_matrix_of_nicematrix_stays(self):
        for environment in ("pNiceMatrix", "NiceArray", "NiceArrayWithDelims"):
            text = ("$$\n\\begin{%s}{cc|c}[first-row,last-col]\n\\Block{2-1}{A}&b&x^2\\\\\n&&\\Cdots\n\\end{%s}\n$$\n"
                    % (environment, environment))
            with self.subTest(environment):
                result = format_text(text)
                self.assertEqual((result.text, result.left), (text, []))

    def test_a_diagram_stays(self):
        text = "$$\n\\begin{tikzcd}\nX \\ar[rr, bend right, \"g\\circ f\", swap] & Y\n\\end{tikzcd}\n\\mathpunct{.}\n$$\n"
        result = format_text(text)
        self.assertEqual((result.text, result.left), (text, []))

    def test_a_script_in_two_pairs_of_braces_loses_one_in_a_diagram_too(self):
        text = '$$\n\\begin{tikzcd}\n\\mathcal{C}^{%s} \\ar[r, "{F_{%s}, G}"] & |[xshift={{1cm}}]| Y\n\\end{tikzcd}\n$$\n'
        self.assertEqual(display(text % (r"{\mathrm{op}}", "{ij}")), text % (r"\mathrm{op}", "ij"))


class Posts(unittest.TestCase):
    def test_only_formulas_change(self):
        text = ('---\ntitle: "On $a+b$"\n---\nCode `$a+b$`, \\$5, *em* $a+b$-th, <code>$a+b$</code>.\n\nFrom $5 to $6.\n\n```\n$a+b$\n```\n\n'
                '<!-- $a+b$ -->\n\n| $x_1$ | $\\mathrm A$  |\n\nA span $$a+b$$ in a line.<span class="qed">$\\square$</span>\n')
        self.assertEqual(format_text(text).text, text.replace("$a+b$-th", "$a + b$-th").replace("$x_1$", "$x_{1}$")
                         .replace("$\\mathrm A$", "$\\mathrm{A}$").replace("$$a+b$$", "$$a + b$$"))

    def test_a_post_with_an_open_display_stays_as_it_is(self):
        for text, line in [("$x^2$\n\n$$\n\\begin{align}\na&=b\n\\end{align}\n\nText with $x^2$.\n", 3),
                           ("$$\na=b\n\nso that\n\n$$\nc=d\n$$\n\nand also\n\n$$\ne\n$$\n\n$$\nf\n", 1),
                           ("Text $$ a+b\n\n$$\nc\n$$\n", 1)]:
            with self.subTest(text):
                result = format_text(text)
                self.assertEqual(result.text, text)
                self.assertEqual([at for at, _ in result.left], [line])
                self.assertIn("not closed", result.left[0][1])

    def test_lines_are_counted_from_the_top_of_the_file(self):
        self.assertEqual(format_text("---\ntitle: x\n---\nText.\n\n$a^{b$\n").left[0][0], 6)


class SameResult(unittest.TestCase):
    def test_what_tex_tells_apart(self):
        for one, other in [("a b", r"a\,b"), ("x^12", "x^{12}"), ("a{=}b", "a=b"), (r"\\[2pt]x", r"\\ [2pt]x"), (r"\text{a b}", r"\text{ab}"),
                           (r"\sup{A}", r"\sup A"), ("{a b}", "{ab}"), (r"\alpha b", r"\alphab"), (r"\frac12 3", r"\frac1{23}")]:
            with self.subTest((one, other)):
                self.assertNotEqual(signature(one), signature(other))

    def test_what_tex_reads_alike(self):
        for one, other in [("a^n", "a^{n}"), (r"\mathbb R", r"\mathbb{R}"), (r"\frac12", r"\frac{1}{2}"), ("a+b", "a +\n b"),
                           (r"x^\mathrm{T}", r"x^{\mathrm{T}}"), (r"\sqrt[n]a", r"\sqrt [n] {a}")]:
            with self.subTest((one, other)):
                self.assertEqual(signature(one), signature(other))

    def test_careless_formulas_keep_their_tokens_and_settle(self):
        pick = random.Random(0).choice
        symbols = (r"a b x 1 2 12 \alpha \infty + - * = < : , ; ! ' | \| / . ( ) [ ] \{ \} \in \le \cup \setminus \ast \to \colon "
                   r"\sum \lim \sup \log \dots \forall \quad \, \; \! \mathbb{R} \text{if } \mathrm{T} \frac{a+b}2 \sqrt2 \not\in "
                   r"\left(a+b\right) \begin{bmatrix}1&-x\\y_1&2\end{bmatrix} \begin{cases}a+b&c\\d\end{cases} {} {a+b} "
                   r"{x} {{a}} {x_1} {\mathrm{op}} {=} \overset{{a}}{=} \frac{{a+b}}{{x}} \hat{{x}}").split(" ")
        letters = lambda tex: [token for token in signature(tex) if token not in ("{", "}", " ")]
        for _ in range(1500):
            tex = ""
            for _ in range(pick(range(1, 9))):
                tex += pick(["", " ", "\n"]) + pick(symbols) + pick(["", "", "", "_1", "^n", "_{i\\in I}", "^{n+1}", "^ \\ast", "_{i,j}", "^{{n}}", "_{{a}b}"])
                tex = tex.replace("'^", "^") + pick(["", " "])
            text = "$$%s$$" % tex
            result = format_text(text)
            if not result.left:
                self.assertEqual(letters(tex), letters(result.text[2:-2]), text)
                self.assertNotIn("{{", result.text, text)
            self.assertEqual(format_text(result.text).text, result.text, text)
            self.assertFalse([reason for _, reason in result.left if "tokens" in reason], text)


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.post = Path(folder.name) / "2026-12-10-Post.md"
        self.post.write_text("$a^n$ and $a^{b$\n", encoding="utf-8")
        os.utime(self.post, (1_700_000_000, 1_700_000_001))

    def run_script(self, *arguments):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = format_math.main([*arguments, str(self.post)])
        return code, out.getvalue(), err.getvalue()

    def test_a_new_layout_is_no_edit(self):
        code, out, _ = self.run_script()
        self.assertEqual(code, 0)
        self.assertEqual(self.post.read_text(encoding="utf-8"), "$a^{n}$ and $a^{b$\n")
        self.assertEqual(self.post.stat().st_mtime, 1_700_000_001)  # last_modified_at is taken from it
        self.assertRegex(out, r"(?m)^Laid out: .*Post\.md \(1 formula\)$")
        self.assertRegex(out, r"(?m)^Left as written: .*Post\.md:1: no } at the end$")

    def test_check_and_diff_change_nothing(self):
        before = self.post.read_bytes()
        self.assertEqual(self.run_script("--check")[0], 1)
        code, out, _ = self.run_script("--diff")
        self.assertEqual(code, 0)
        self.assertIn("+$a^{n}$ and $a^{b$", out)
        self.assertEqual(self.post.read_bytes(), before)


class Macros(unittest.TestCase):
    """The posts' macros (_posts/Macros.md) give way to what they stand for, before the layout."""

    def setUp(self):
        saved = format_math.MACROS
        format_math.MACROS = {"hom": r"\operatorname{Hom}", "end": r"\operatorname{End}", "seq": r"\subseteq",
                              "-": r"\setminus", "R": r"\mathbb{R}", "and": r"\quad \text{and} \quad",
                              "id": r"\operatorname{id}"}
        self.addCleanup(setattr, format_math, "MACROS", saved)

    def test_written_out_and_laid_out(self):
        for typed, written in [(r"\hom(V,W)", r"\operatorname{Hom}(V, W)"), (r"A\seq B", r"A \subseteq B"),
                               (r"\R^n\-\R", r"\mathbb{R}^{n} \setminus \mathbb{R}"), (r"x\and y", r"x \quad \text{and} \quad y")]:
            with self.subTest(typed):
                self.assertEqual(inline(typed), written)

    def test_a_latex_name_keeps_its_meaning_where_its_argument_follows(self):
        self.assertEqual(display("$$\n\\begin{aligned}\nf&\\in\\end(V)\n\\end{aligned}\n$$\n"),
                         "$$\n\\begin{aligned}\n  f &\\in \\operatorname{End}(V)\n\\end{aligned}\n$$\n")

    def test_also_where_the_layout_leaves_a_formula_as_typed(self):
        diagram = '$$\n\\begin{tikzcd}\nV \\ar[r, "\\id"] & W\n\\end{tikzcd}\n$$\n'
        self.assertEqual(display(diagram), diagram.replace(r"\id", r"\operatorname{id}"))
        result = format_text(r"$\hom % a comment$")
        self.assertEqual(result.text, r"$\operatorname{Hom} % a comment$")
        self.assertTrue(result.left)

    def test_counted_as_a_change(self):
        self.assertEqual(format_text(r"Let $\hom$ be.").changed, 1)
        self.assertEqual(format_text(r"Let $\phi$ be.").changed, 0)

    def test_the_vaults_note_is_read(self):
        # Checked against the note's own first definition, whichever it is: the user adds and
        # removes macros there.
        import tex_macros
        first = re.search(r"^\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}$",
                          tex_macros.NOTE.read_text(encoding="utf-8"), re.M)
        self.assertIsNotNone(first, "the note defines no macro")
        self.assertEqual(tex_macros.load().get(first.group(1)), first.group(2))


class MacroCopies(unittest.TestCase):
    """Obsidian writes the macros out too, in a note shown in Reading view (the Math Preview plugin),
    and alike: on _tests/tex_macros_cases.json, which tex_macros.py is held to as well."""

    ROOT = Path(__file__).resolve().parents[1]
    STUB = """
      const Module = require("module");
      const load = Module._load;
      Module._load = function (request, ...rest) {
        if (request === "obsidian") return { MarkdownView: class {}, Plugin: class {}, loadMathJax: async () => {} };
        return load.call(this, request, ...rest);
      };
      const plugin = require("./_posts/.obsidian/plugins/math-preview/main.js");
      const input = JSON.parse(require("fs").readFileSync(0, "utf8"));
    """

    def setUp(self):
        import json
        import shutil
        if not shutil.which("node"):
            self.skipTest("no node")
        self.cases = json.loads((self.ROOT / "_tests" / "tex_macros_cases.json").read_text(encoding="utf-8"))

    def plugin(self, script, data):
        """What the script prints, as JSON, with the plugin's functions at hand and `data` as `input`."""
        import json
        import subprocess
        output = subprocess.run(["node", "-e", self.STUB + script], input=json.dumps(data), cwd=self.ROOT,
                                capture_output=True, text=True, check=True).stdout
        return json.loads(output)

    def test_the_plugin_reads_and_writes_out_as_tex_macros_py_does(self):
        import tex_macros
        macros = tex_macros.parse(self.cases["note"])
        self.assertEqual(macros, self.cases["parsed"])
        expanded = [tex_macros.expand(typed, macros) for typed, _ in self.cases["cases"]]
        self.assertEqual(expanded, [written for _, written in self.cases["cases"]])
        self.assertEqual(self.plugin("""
          const macros = plugin.parseMacros(input.note);
          console.log(JSON.stringify({ parsed: Object.fromEntries(macros),
                                       expanded: input.cases.map(([typed]) => plugin.expandMacros(typed, macros)) }));
        """, self.cases), {"parsed": macros, "expanded": expanded})

    def test_the_plugin_finds_the_formulas_that_publish_finds(self):
        from sync_posts_front_matter import FRONT_MATTER_RE, POSTS_ROOT, post_paths
        notes = [note for note, _ in self.cases["notes"]] + [path.read_text(encoding="utf-8")
                                                             for path in post_paths(POSTS_ROOT)]
        bodies = [note[FRONT_MATTER_RE.match(note).end():] if FRONT_MATTER_RE.match(note) else note for note in notes]
        found = []
        for body in bodies:
            try:
                found.append([body[formula.start:formula.end] for formula in format_math.formulas(body)])
            except format_math.Unclosed:
                found.append(None)
        self.assertEqual(self.plugin("""
          console.log(JSON.stringify(input.map((body) =>
            plugin.formulaRanges(body)?.map(([from, to]) => body.slice(from, to)) ?? null)));
        """, bodies), found)

    def test_the_plugin_writes_out_a_note_and_publish_lays_out_the_same(self):
        written = self.plugin("""
          const macros = plugin.parseMacros(input.note);
          console.log(JSON.stringify(input.notes.map(([note]) => plugin.writeOutMacros(note, macros))));
        """, self.cases)
        self.assertEqual(written, [after for _, after in self.cases["notes"]])
        saved = format_math.MACROS
        format_math.MACROS = self.cases["parsed"]
        self.addCleanup(setattr, format_math, "MACROS", saved)
        for (note, _), after in zip(self.cases["notes"], written):
            with self.subTest(note):
                self.assertEqual(format_text(after).text, format_text(note).text)


if __name__ == "__main__":
    unittest.main()
