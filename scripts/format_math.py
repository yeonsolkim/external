#!/usr/bin/env python3
"""
Set the TeX of the posts' formulas in one standard layout, without changing what it typesets.

    python3 scripts/format_math.py              every post, in place (what Preview and Publish run)
    python3 scripts/format_math.py POST...      only these posts
    ... --check                                 change nothing; exit 1 if a post would change
    ... --diff                                  change nothing; show what would change

    $a^n+b_1$                    ->  $a^{n} + b_{1}$
    $\\mathcal P(X)$              ->  $\\mathcal{P}(X)$
    $\\frac12\\sum_{i\\in I}x_i$    ->  $\\frac{1}{2} \\sum_{i \\in I} x_{i}$

The layout:

- A sub- or superscript and the argument of a command stand in braces, and in one pair of them:
  \\overset{{\\mathrm{op}}}{\\circ} is what a macro leaves whose own text is in braces. A symbol by
  itself, as in \\inf {S} or {F}_{n}, needs none. Braces that do something stay (is_idle).
- Spaces go where TeX sets space: around a binary operation or a relation, after a comma, after
  \\sum or \\sup. A sign is no operation, so -1 and (-x) stay together. Between two ordinary
  symbols, where TeX sets none, a space the author typed stays.
- A script of a few symbols is written without spaces, as in k=1, n+1 or i,j. One that holds a
  bracket or an operator with a name, as in i \\in I, is spaced like the rest.
- A display on one line is `$$ ... $$`. One on several lines has its dollars on lines of their
  own, each row of an environment on a line, and what an environment or a broken \\left...\\right
  holds indented by two spaces. The columns of a matrix or of cases line up. A matrix the author
  typed on one line stays on it.
- Where the author broke a line, the break stays, unless it leaves an operator at the end of its
  line or alone on it: the operator then opens the next line. Blank lines go.

Only white space and braces that do nothing ever change. Each formula is read again after it is
laid out, and kept as it was written unless the two have the same tokens (`signature`) and the
narration reads them alike (_narrator/skeleton.py), so that laying a formula out never costs a
recording. Taking its braces out may, where a section was recorded with them: Publish does it first.
A formula the script cannot read (an unbalanced brace, a comment, an environment it does not know)
stays as it is, and so does a post in which a `$$` is not closed, where nothing tells the formulas
from the text between them. A diagram and a matrix of nicematrix are laid out by hand.

Before the layout, a macro of the posts gives way to the TeX it stands for, in every formula,
diagrams and formulas left as typed included: `$\\dom f\\seq\\R$` ->
`$\\operatorname{dom} f \\subseteq \\mathbb{R}$`. The macros are the `\\newcommand` lines of the
vault's note _posts/Macros.md (scripts/tex_macros.py); `\\end{...}` and `\\tag{...}` keep their
LaTeX meaning. So a post reaches the site, the book and the narration in standard TeX, and nothing
there reads the note.

What counts as a formula is what the site typesets as one (_plugins/inline_math_preprocessor.rb).
A post keeps its modification time, from which `last_modified_at` is taken: a new layout is no edit.
"""
from __future__ import annotations

import argparse
import difflib
import os
from pathlib import Path
import re
import sys
import traceback
from typing import Callable, Dict, Iterable, List, NamedTuple, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from sync_posts_front_matter import FRONT_MATTER_RE, POSTS_ROOT, post_paths  # noqa: E402
from _narrator.skeleton import TEX_ARGUMENTS, reading_key  # noqa: E402
import tex_macros  # noqa: E402

INDENT = "  "
MATRIX_WIDTH = 72  # a matrix typed on one line stays on it up to this many characters
COLUMN_PADDING = 24  # a column is padded to one width unless a cell would get more spaces than this
SHORT_SCRIPT = 2  # the most operators and commas in a script that is written without spaces


# == what TeX knows about its commands ================================================================
# The classes of The TeXbook, chapter 17, with a few of our own for the layout.
def words(text: str) -> List[str]:
    return text.split()


RELATIONS = words("""
    in ni owns notin subset supset subseteq supseteq subsetneq supsetneq nsubseteq nsupseteq
    subseteqq supseteqq subsetneqq supsetneqq nsubseteqq nsupseteqq varsubsetneq varsupsetneq
    varsubsetneqq varsupsetneqq Subset Supset sqsubset sqsupset sqsubseteq sqsupseteq
    le leq ge geq ne neq lt gt ll gg lll ggg llless gggtr leqq geqq leqslant geqslant eqslantless
    eqslantgtr lesssim gtrsim lessapprox gtrapprox approxeq lessdot gtrdot lessgtr gtrless
    lesseqgtr gtreqless lesseqqgtr gtreqqless lneq gneq lneqq gneqq lvertneqq gvertneqq lnsim
    gnsim lnapprox gnapprox nless ngtr nleq ngeq nleqslant ngeqslant nleqq ngeqq
    equiv sim simeq approx cong ncong nsim doteq doteqdot Doteq risingdotseq fallingdotseq eqcirc
    circeq triangleq bumpeq Bumpeq backsim backsimeq eqsim thicksim thickapprox asymp propto
    varpropto prec succ preceq succeq preccurlyeq succcurlyeq curlyeqprec curlyeqsucc precsim
    succsim precapprox succapprox nprec nsucc npreceq nsucceq precneqq succneqq precnsim succnsim
    precnapprox succnapprox mid nmid shortmid nshortmid parallel nparallel shortparallel
    nshortparallel perp models vdash dashv vDash Vdash Vvdash nvdash nvDash nVdash nVDash
    trianglelefteq trianglerighteq ntriangleleft ntriangleright ntrianglelefteq ntrianglerighteq
    vartriangle vartriangleleft vartriangleright blacktriangleleft blacktriangleright bowtie Join smile
    frown smallsmile smallfrown between pitchfork backepsilon therefore because
    to gets leftarrow rightarrow leftrightarrow Leftarrow Rightarrow Leftrightarrow longleftarrow
    longrightarrow longleftrightarrow Longleftarrow Longrightarrow Longleftrightarrow mapsto
    longmapsto hookleftarrow hookrightarrow iff implies impliedby uparrow downarrow updownarrow
    Uparrow Downarrow Updownarrow nearrow searrow swarrow nwarrow leftharpoonup leftharpoondown
    rightharpoonup rightharpoondown upharpoonleft upharpoonright downharpoonleft downharpoonright
    restriction rightleftharpoons leftrightharpoons twoheadleftarrow twoheadrightarrow
    leftarrowtail rightarrowtail leftleftarrows rightrightarrows leftrightarrows rightleftarrows
    upuparrows downdownarrows Lleftarrow Rrightarrow looparrowleft looparrowright curvearrowleft
    curvearrowright circlearrowleft circlearrowright Lsh Rsh rightsquigarrow leftrightsquigarrow
    leadsto multimap nleftarrow nrightarrow nleftrightarrow nLeftarrow nRightarrow nLeftrightarrow
    dashleftarrow dashrightarrow coloneqq Coloneqq eqqcolon Eqqcolon coloneq Coloneq eqcolon
    Eqcolon vcentcolon dblcolon colonapprox Colonapprox colonsim Colonsim
""")
BINARIES = words("""
    pm mp times div cdot ast star circ bullet cap cup uplus sqcap sqcup vee wedge land lor setminus
    smallsetminus wr diamond bigtriangleup bigtriangledown triangleleft triangleright lhd rhd unlhd
    unrhd oplus ominus otimes oslash odot bigcirc dagger ddagger amalg ltimes rtimes leftthreetimes
    rightthreetimes curlywedge curlyvee dotplus centerdot divideontimes barwedge veebar
    doublebarwedge boxplus boxminus boxtimes boxdot circleddash circledast circledcirc intercal Cap
    Cup doublecap doublecup bmod whitestar
""")
# \sum and its kin stand apart from what they run over; so does \lim once it has a limit.
OPERATORS = words("""
    sum prod coprod int iint iiint iiiint idotsint oint oiint oiiint intop smallint bigcup bigcap
    bigsqcup bigvee bigwedge bigoplus bigotimes bigodot biguplus
""")
LIMIT_FUNCTIONS = words("lim limsup liminf sup inf max min varlimsup varliminf varinjlim varprojlim injlim projlim")
FUNCTIONS = words("""
    arccos arcsin arctan arg cos cosh cot coth csc deg det dim exp gcd hom ker lg ln log sec sin
    sinh tan tanh Pr
""")
QUANTIFIERS = words("forall exists nexists")
OPENERS = words("lbrace lbrack langle lfloor lceil lvert lVert lgroup lmoustache ulcorner llcorner lparen")
CLOSERS = words("rbrace rbrack rangle rfloor rceil rvert rVert rgroup rmoustache urcorner lrcorner rparen")
DOTS = words("dots ldots cdots dotsc dotsb dotsm dotsi dotso")
SPACES = words("quad qquad enspace enskip thickspace medspace allowbreak nobreak goodbreak badbreak break")
THIN_SPACES = words("thinspace negthinspace negmedspace negthickspace nobreakspace")
STYLES = words("""
    displaystyle textstyle scriptstyle scriptscriptstyle rm bf it cal tt sf mit tiny scriptsize
    small normalsize large Large LARGE huge Huge
""")
INFIXES = words("over atop choose brace brack")
# The symbols that stand for something by themselves. A command that is not in any of these lists may
# be a macro, so what follows it in braces is left as it is written.
ORDINARIES = words("""
    alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa varkappa lambda mu
    nu xi pi varpi rho varrho sigma varsigma tau upsilon phi varphi chi psi omega digamma Gamma
    Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega varGamma varDelta varTheta varLambda varXi
    varPi varSigma varUpsilon varPhi varPsi varOmega infty emptyset varnothing partial nabla ell
    hbar hslash imath jmath Re Im wp aleph beth gimel daleth top bot angle measuredangle
    sphericalangle triangle triangledown blacktriangle blacktriangledown square Box
    blacksquare Diamond lozenge blacklozenge bigstar natural flat sharp clubsuit diamondsuit
    heartsuit spadesuit prime backprime neg lnot surd mho eth Finv Game complement Bbbk backslash
    checkmark maltese circledR circledS yen diagup diagdown mathstrut strut vdots ddots adots S P
    dag ddag copyright pounds degree bigsquare
""")

KINDS: Dict[str, str] = {}
for kind, names in {
    "rel": RELATIONS, "bin": BINARIES, "op": OPERATORS, "lim": LIMIT_FUNCTIONS, "fn": FUNCTIONS,
    "quant": QUANTIFIERS, "open": OPENERS, "close": CLOSERS, "dots": DOTS, "space": SPACES,
    "thin": THIN_SPACES, "style": STYLES, "infix": INFIXES, "ord": ORDINARIES,
}.items():
    KINDS.update((name, kind) for name in names)
KINDS.update(colon="punct", ldotp="punct", cdotp="punct", vert="vert", Vert="vert", notag="tag", nonumber="tag",
             hline="line", hdashline="line")

CHARACTERS = {
    "+": "bin", "-": "bin", "*": "bin", "=": "rel", "<": "rel", ">": "rel", ":": "rel", ",": "punct",
    ";": "punct", "(": "open", "[": "open", ")": "close", "]": "close", "!": "close", "?": "close",
    "|": "vert", "/": "slash", "~": "thin", ".": "stop",
}
CONTROL_SYMBOLS = {
    r"\{": "open", r"\}": "close", r"\|": "vert", r"\,": "thin", r"\!": "thin", r"\;": "space", r"\:": "space",
    r"\>": "space", r"\ ": "space", r"\&": "ord", r"\%": "ord", r"\$": "ord", r"\#": "ord", r"\_": "ord",
    r"\/": "thin",
}

# What \left, \right and \big take.
DELIMITERS = set(r"( ) [ ] | / . < > \{ \} \| \vert \Vert \backslash".split()) | {"\\" + name for name in words(
    "uparrow downarrow updownarrow Uparrow Downarrow Updownarrow") + OPENERS + CLOSERS}

# What a command takes, one letter an argument:
#   m  a formula                         s  a formula in a smaller size, like a script
#   l  letters, as of a font command     t  text, kept to the letter
#   n  the name of an operator           r  a length, a colour, a name: kept to the letter
#   O  a formula in brackets, optional   o  the same for what is kept to the letter
#   *  a star, optional
# and the kind of the result; "base" is the kind of the last argument.
COMMANDS: Dict[str, Tuple[str, str]] = {}
for signature_, kind, names in [
    ("l", "ord", """mathbb mathbf mathcal mathfrak mathit mathrm mathsf mathscr mathtt mathnormal boldsymbol bm
                    pmb Bbb frak symbb symbf symcal symfrak symit symrm symsf symscr symup mathup"""),
    ("m", "ord", """hat widehat check widecheck tilde widetilde acute grave dot ddot dddot ddddot breve bar vec
                    mathring overline underline overbrace underbrace overparen underparen overrightarrow
                    overleftarrow overleftrightarrow underrightarrow underleftarrow underleftrightarrow cancel
                    bcancel xcancel boxed phantom hphantom vphantom mathclap mathllap mathrlap mathord substack
                    lowparen"""),
    ("mm", "ord", "frac dfrac tfrac binom dbinom tbinom"),
    ("omm", "ord", "cfrac"),
    ("om", "ord", "smash bbox"),
    ("Om", "ord", "sqrt"),
    ("oom", "ord", "mathmakebox"),
    ("sm", "base", "overset underset"),
    ("ssm", "base", "overunderset"),
    ("sm", "rel", "stackrel"),
    ("Os", "rel", """xrightarrow xleftarrow xleftrightarrow xRightarrow xLeftarrow xLeftrightarrow xhookleftarrow
                     xhookrightarrow xmapsto xrightharpoonup xrightharpoondown xleftharpoonup xleftharpoondown
                     xrightleftharpoons xleftrightharpoons xtwoheadrightarrow xtwoheadleftarrow xlongequal"""),
    ("m", "bin", "mathbin"), ("m", "rel", "mathrel"), ("m", "op", "mathop"), ("m", "open", "mathopen"),
    ("m", "close", "mathclose"), ("m", "punct", "mathpunct"), ("m", "ord", "mathinner"),
    ("*n", "fn", "operatorname"),
    ("m", "mod", "pmod pod mod"),
    ("t", "text", "text textrm textit textbf textsf texttt textnormal textup textsl textsc textmd mbox hbox fbox"),
    ("t", "line", "intertext shortintertext"),
    ("*t", "tag", "tag"), ("r", "tag", "label"), ("r", "ord", "ref eqref"),
    ("*r", "space", "hspace"), ("r", "space", "mspace"),
    ("orr", "ord", "rule"), ("or", "ord", "unicode"), ("r", "line", "cline"), ("r", "style", "color"),
    ("rm", "base", "textcolor href class cssId style"), ("rom", "ord", "enclose"),
]:
    COMMANDS.update((name, (signature_, kind)) for name in words(names))

# Environments: one formula a row, or the cells of a grid; with what follows \begin{...}.
ROW_ENVIRONMENTS = {
    "align": "", "align*": "", "flalign": "", "flalign*": "", "alignat": "r", "alignat*": "r", "aligned": "o",
    "alignedat": "or", "gather": "", "gather*": "", "gathered": "o", "split": "", "multline": "", "multline*": "",
    "equation": "", "equation*": "", "eqnarray": "", "eqnarray*": "",
}
MATRICES = {
    "matrix": "", "pmatrix": "", "bmatrix": "", "Bmatrix": "", "vmatrix": "", "Vmatrix": "", "smallmatrix": "",
    "array": "or", "subarray": "r", "matrix*": "o", "pmatrix*": "o", "bmatrix*": "o", "Bmatrix*": "o",
    "vmatrix*": "o", "Vmatrix*": "o",
}
CASES = {"cases": "", "dcases": "", "rcases": "", "drcases": ""}
ENVIRONMENTS = {**ROW_ENVIRONMENTS, **MATRICES, **CASES}

# Commands whose effect reaches past a formula's own tokens, or whose arguments have a syntax of their own.
UNREADABLE = set(words("""
    def gdef edef xdef let futurelet newcommand renewcommand providecommand DeclareMathOperator newenvironment
    renewenvironment require catcode char mathchar mathchardef verb csname expandafter noexpand root of cr crcr
    noalign omit span multicolumn above abovewithdelims overwithdelims atopwithdelims halign valign hfill hfil hss
    kern mkern hskip mskip vskip vcenter hbadness begingroup endgroup bgroup egroup displaylines eqalign eqalignno
    raisebox parbox input include
"""))
# \raise and \lower take a length as TeX reads one, \raise.5em{x} or \raise{.5em}{x}.
LENGTH = r"(?:\{\s*[-+]?\s*[\d.]+\s*[a-z]{2}\s*\}|[-+]?\s*[\d.]+\s*(?:pt|em|ex|mu|cm|mm|in|bp|pc|dd|cc|sp|px))"
SHIFT_RE = re.compile(r"\\(?:raise|lower|moveleft|moveright)\s*" + LENGTH + r"\s*")

TOKEN_RE = re.compile(r"\\[A-Za-z]+|\\.|.", re.S)
WHITE_RE = re.compile(r"\s*")
NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")
DELIMITER_RE = re.compile(r"\\(?:left|right|middle|(?:big|Big|bigg|Bigg)[lrm]?)\Z")
ENDS_IN_WORD_RE = re.compile(r"(?<!\\)(?:\\\\)*\\[A-Za-z]+\Z")
WORD_RE = re.compile(r"\\[A-Za-z]+\Z")


class Unreadable(Exception):
    """A formula that stays as it is written, with the reason."""


# == the formula, read ===============================================================================
class Node:
    """One item of a formula: a symbol, a group, a command with its arguments. `kind` decides the space
    around it; `space` and `newline` say what stood before it in the source."""

    kind = "ord"
    worded = False  # its edge is a command's name, as of \in or \lbrace, not a character
    space = newline = False

    def __init__(self) -> None:
        self.tail: List["Script"] = []  # its primes, scripts and \limits, in their order
        self.printed: Dict[bool, List[str]] = {}

    def body(self, broken: bool) -> List[str]:
        raise NotImplementedError

    def lines(self, broken: bool = False) -> List[str]:
        """The item as it is printed: one line, unless `broken` allows more. Worked out once, when the
        whole formula has been read: its neighbours ask again and again."""
        if broken not in self.printed:
            out = self.body(broken)
            out[-1] += "".join(script.text() for script in self.tail)
            self.printed[broken] = out
        return self.printed[broken]

    def children(self) -> Iterable["Node"]:
        return ()


class Script:
    r"""A script, or a prime or \limits, which has no nodes. `bare`: typed without braces, as in
    x^\pmod{2}, where braces would change the result; x^\mathrm{T} takes them (TEX_ARGUMENTS)."""

    def __init__(self, mark: str, nodes: Optional[List[Node]] = None, bare: bool = False) -> None:
        self.mark = mark
        self.nodes = nodes
        self.bare = bare

    def text(self) -> str:
        if self.nodes is None:
            return self.mark
        return self.mark + (flat(self.nodes) if self.bare else in_braces(script(self.nodes)))


class Symbol(Node):
    def __init__(self, text: str, kind: str, worded: Optional[bool] = None) -> None:
        super().__init__()
        self.text = text
        self.kind = kind
        self.worded = bool(WORD_RE.match(text)) if worded is None else worded

    def body(self, broken: bool) -> List[str]:
        return [self.text]


class Group(Node):
    def __init__(self, nodes: List[Node], braces: Tuple[int, int]) -> None:
        super().__init__()
        self.nodes = nodes
        self.braces = braces  # where the two stand in the source

    def body(self, broken: bool) -> List[str]:
        return braced(self.nodes, broken)

    def children(self) -> Iterable[Node]:
        return self.nodes


class Argument(NamedTuple):
    letter: str
    nodes: List[Node]
    text: str  # what is kept to the letter, its brackets included


class Command(Node):
    worded = True

    def __init__(self, name: str, kind: str, arguments: List[Argument]) -> None:
        super().__init__()
        self.name = name
        self.arguments = arguments
        self.kind = only_kind(arguments[-1].nodes) if kind == "base" else kind

    def body(self, broken: bool) -> List[str]:
        out = [self.name]
        for letter, nodes, text in self.arguments:
            if letter in "ml":
                piece = braced(nodes, broken, tight=letter == "l")
            elif letter == "s":
                piece = [in_braces(script(nodes))]
            elif letter == "O":
                piece = ["[%s]" % script(nodes)]
            else:
                piece = [text]
            out[-1] += piece[0]
            out += piece[1:]
        return out

    def children(self) -> Iterable[Node]:
        return [node for argument in self.arguments for node in argument.nodes]


class Fence(Node):
    r"""\left( ... \right)"""

    kind = "fence"

    def __init__(self, left: str, nodes: List[Node], right: str, newline_inside: bool) -> None:
        super().__init__()
        self.left, self.nodes, self.right = left, nodes, right  # the delimiters alone
        self.newline_inside = newline_inside  # the author broke the line after \left(

    def body(self, broken: bool) -> List[str]:
        left, right = r"\left" + self.left, r"\right" + self.right
        if broken:
            inner = layout(self.nodes)
            if self.newline_inside or len(inner) > 1:
                return [left] + [INDENT + line for line in inner] + [right]
        inside = flat(self.nodes)
        before, after = (" " if inside and WORD_RE.match(delimiter) else "" for delimiter in (self.left, self.right))
        before = before or apart(left, inside)
        return [left + before + inside + after + right]

    def children(self) -> Iterable[Node]:
        return self.nodes


class Row(NamedTuple):
    cells: List[List[Node]]
    breaks: List[bool]  # for each cell, whether the author broke the line before its &
    end: str  # \\ with its star and its length, or nothing after the last row


class Environment(Node):
    kind = "env"

    def __init__(self, name: str, arguments: str, rows: List[Row], newline_inside: bool) -> None:
        super().__init__()
        self.name, self.arguments, self.rows = name, arguments, rows
        self.newline_inside = newline_inside

    def one_line(self) -> str:
        pieces = ["\\begin{%s}%s" % (self.name, self.arguments)]
        for row in self.rows:
            for index, cell in enumerate(row.cells):
                pieces += ["&"] * (index > 0) + [flat(cell)]
            pieces.append(row.end)
        return " ".join(piece for piece in pieces + ["\\end{%s}" % self.name] if piece)

    def body(self, broken: bool) -> List[str]:
        if not broken:
            return [self.one_line()]
        if self.name in MATRICES and not self.newline_inside and len(self.one_line()) <= MATRIX_WIDTH:
            return [self.one_line()]
        inner = rows_of(self.rows) if self.name in ROW_ENVIRONMENTS else grid(self.rows)
        return (["\\begin{%s}%s" % (self.name, self.arguments)] + [INDENT + line for line in inner] +
                ["\\end{%s}" % self.name])

    def children(self) -> Iterable[Node]:
        return [node for row in self.rows for cell in row.cells for node in cell]


class Reader:
    """A formula's TeX -> its nodes. Whatever it does not understand is Unreadable."""

    def __init__(self, tex: str) -> None:
        self.tex = tex
        self.at = 0

    # -- tokens ---------------------------------------------------------------------------------
    def white(self) -> Tuple[bool, bool]:
        """Skips white space; whether there was any, and whether it broke the line."""
        found = WHITE_RE.match(self.tex, self.at).group()
        self.at += len(found)
        return bool(found), "\n" in found

    def peek(self) -> str:
        found = TOKEN_RE.match(self.tex, self.at)
        token = found.group() if found else ""
        if token in ("%", "$", "#"):
            raise Unreadable({"%": "a comment", "$": "a dollar sign", "#": "a parameter"}[token] + " in a formula")
        return token

    def take(self) -> str:
        token = self.peek()
        self.at += len(token)
        return token

    def raw(self, opening: str, closing: str) -> str:
        """A bracketed stretch as it is written, brackets included."""
        start, depth = self.at, 0
        while True:
            found = TOKEN_RE.match(self.tex, self.at)
            if not found:
                raise Unreadable("an argument without its closing %s" % closing)
            token = found.group()
            self.at = found.end()
            if token == opening and (opening == "{" or self.at == start + 1):
                depth += 1
            elif opening == "[" and token == "{":
                self.at -= 1
                self.raw("{", "}")
            elif token == closing:
                depth -= 1
                if depth == 0:
                    return self.tex[start:self.at]

    # -- lists ----------------------------------------------------------------------------------
    def read(self, *closers: str, after_ampersand: bool = False) -> List[Node]:
        """The nodes up to one of `closers`, which is left unread, or to the end."""
        nodes: List[Node] = []
        while True:
            space, newline = self.white()
            token = self.peek()
            if token in closers or not token:
                if closers and not token:
                    raise Unreadable("no %s at the end" % closers[0])
                self.newline_before_closer = newline
                settle(nodes, after_ampersand)
                return nodes
            if token in ("^", "_", "'") or token in (r"\limits", r"\nolimits"):
                if not nodes or nodes[-1].kind in ("space", "thin", "style", "row", "tag", "line", "infix"):
                    nodes.append(self.placed(Symbol("", "ord"), space, newline))
                self.take()
                if token not in "^_":
                    nodes[-1].tail.append(Script(token))
                    continue
                argument, in_braces = self.argument()
                first = argument[0] if argument else None
                bare = not in_braces and isinstance(first, Command) and first.name not in TEX_ARGUMENTS
                nodes[-1].tail.append(Script(token, argument, bare))
                continue
            nodes.append(self.placed(self.node(token), space, newline))

    @staticmethod
    def placed(node: Node, space: bool, newline: bool) -> Node:
        node.space, node.newline = space, newline
        return node

    def argument(self) -> Tuple[List[Node], bool]:
        """What a script or a command takes, a braced group or else the next token, and whether it stood
        in braces."""
        self.white()
        token = self.peek()
        if token == "{":
            return self.group(), True
        if not token or token in ("}", "&", "^", "_", "'", r"\\", r"\end", r"\right"):
            raise Unreadable("a script or a command without its argument")
        if token.isdigit():  # one digit: x^12 is x^{1}2
            self.take()
            return [Symbol(token, "ord")], False
        node = self.node(token)
        if not isinstance(node, Command) and node.lines() != [token]:  # \bigl( or \not= is more than a token
            raise Unreadable("an argument without braces")
        settle([node])
        return [node], False

    def group(self) -> List[Node]:
        self.take()
        nodes = self.read("}")
        self.take()
        return nodes

    # -- one node -------------------------------------------------------------------------------
    def node(self, token: str) -> Node:
        if not token.startswith("\\"):
            return self.character(token)
        if token == r"\\":
            return Symbol(self.row_end(), "row", worded=False)
        if len(token) == 2 and not token[1].isalpha():
            self.take()
            if token[1].isspace():  # a backslash at the end of a line is the space \<space>
                token = "\\ "
            if token not in CONTROL_SYMBOLS:
                raise Unreadable("%s in a formula" % token)
            return Symbol(token, CONTROL_SYMBOLS[token], worded=False)
        return self.command(token)

    def character(self, token: str) -> Node:
        if token == "{":
            start = self.at
            return Group(self.group(), (start, self.at - 1))
        if token in ("}", "&"):
            raise Unreadable("a %s that belongs to nothing" % token)
        number = NUMBER_RE.match(self.tex, self.at)
        if number:
            self.at = number.end()
            return Symbol(number.group(), "ord")
        self.take()
        return Symbol(token, CHARACTERS.get(token, "ord"))

    def row_end(self) -> str:
        """\\\\ with its star and its length. In amsmath, as in MathJax, the [ of a length follows at
        once: after a space it opens the next row's formula."""
        self.take()
        end = r"\\"
        for opening in ("*", "["):
            if self.tex.startswith(opening, self.at):
                end += self.take() if opening == "*" else self.raw("[", "]")
        return end

    def command(self, token: str) -> Node:
        name = token[1:]
        if name in UNREADABLE:
            raise Unreadable("%s in a formula" % token)
        shift = SHIFT_RE.match(self.tex, self.at)
        if shift:
            start, self.at = self.at, shift.end()
            if self.peek() != "{":
                raise Unreadable("%s of something without braces" % token)
            self.raw("{", "}")
            return Symbol(self.tex[start:self.at], "ord", worded=False)
        if name in ("raise", "lower", "moveleft", "moveright"):
            raise Unreadable("%s without a length" % token)
        if name == "begin":
            return self.environment()
        if name in ("end", "right"):
            raise Unreadable("%s that closes nothing" % token)
        self.take()
        if DELIMITER_RE.match(token):
            return self.delimited(token)
        if name == "not":
            self.white()
            following = self.peek()
            if not following or following in "{}^_&" or following == r"\\":
                raise Unreadable(r"\not without a relation")
            node = self.node(following)
            node_text = node.lines()[0]
            glue = " " if node_text[:1].isalpha() else ""
            return Symbol(token + glue + node_text, node.kind if node.kind == "rel" else "ord", worded=True)
        if name in COMMANDS:
            return self.call(token, *COMMANDS[name])
        if name in KINDS:
            return Symbol(token, KINDS[name])
        # Perhaps a macro: what follows it in brackets or braces is its own affair.
        text = token
        while self.tex.startswith(("[", "{"), self.at):
            text += self.raw("[", "]") if self.tex[self.at] == "[" else self.raw("{", "}")
        return Symbol(text, "macro", worded=text == token)

    def call(self, token: str, signature: str, kind: str) -> Node:
        arguments: List[Argument] = []
        for letter in signature:
            at = self.at
            self.white()
            if letter == "*":
                if self.peek() == "*" and self.tex.startswith("*", at):
                    token += self.take()
                    kind = "lim" if kind == "fn" else kind
                else:
                    self.at = at
            elif letter in "oO":
                if self.peek() != "[":
                    self.at = at
                elif letter == "o":
                    arguments.append(Argument(letter, [], self.raw("[", "]")))
                else:
                    self.take()
                    arguments.append(Argument(letter, self.read("]"), ""))
                    self.take()
            elif letter in "mls":
                nodes, in_braces = self.argument()
                if not in_braces and isinstance(nodes[0], Command):  # \hat\mathbf{x}: \hat takes \mathbf alone
                    raise Unreadable("an argument without braces")
                arguments.append(Argument(letter, nodes, ""))
            else:
                if self.peek() != "{":
                    raise Unreadable("%s without braces" % token)
                text = self.raw("{", "}")
                arguments.append(Argument(letter, [], "{%s}" % text[1:-1].strip() if letter == "n" else text))
        return Command(token, kind, arguments)

    def delimiter(self) -> str:
        self.white()
        token = self.take()
        if token not in DELIMITERS:
            raise Unreadable("a delimiter is missing")
        return token

    def delimited(self, token: str) -> Node:
        delimiter = self.delimiter()
        worded = bool(WORD_RE.match(delimiter))
        text = token + delimiter
        if token == r"\middle":
            return Symbol(text, "rel", worded=True)
        if token != r"\left":
            kind = {"l": "open", "r": "close", "m": "rel"}.get(token[-1])
            if token in (r"\big", r"\Big", r"\bigg", r"\Bigg"):
                kind = CHARACTERS.get(delimiter) or CONTROL_SYMBOLS.get(delimiter) or KINDS.get(delimiter[1:])
                kind = kind if kind in ("open", "close") else "ord"
            return Symbol(text, kind, worded=worded)
        newline = "\n" in WHITE_RE.match(self.tex, self.at).group()
        nodes = self.read(r"\right")
        self.take()
        return Fence(delimiter, nodes, self.delimiter(), newline)

    def environment(self) -> Node:
        begin = self.at
        self.take()
        self.white()
        if self.peek() != "{":
            raise Unreadable(r"\begin without a name")
        name = self.raw("{", "}")[1:-1].strip()
        if name not in ENVIRONMENTS:
            raise Unreadable("the environment %s" % name)
        arguments = ""
        for letter in ENVIRONMENTS[name]:
            at = self.at
            self.white()
            if letter == "o" and self.peek() == "[":
                text = self.raw("[", "]")
                if not re.fullmatch(r"\[\s*[a-z]?\s*\]", text):
                    raise Unreadable(r"a formula that \begin{%s} takes for its option" % name)
                arguments += text
            elif letter == "r":
                if self.peek() != "{":
                    raise Unreadable(r"\begin{%s} without its argument" % name)
                arguments += self.raw("{", "}")
            else:
                self.at = at
        rows: List[Row] = []
        cells: List[List[Node]] = []
        breaks = [False]
        while True:
            even = len(cells) % 2 == 1 and name in ROW_ENVIRONMENTS
            cells.append(self.read("&", r"\\", r"\end", after_ampersand=even))
            closer = self.peek()
            if closer == "&":
                breaks.append(self.newline_before_closer)
                self.take()
                continue
            end = self.row_end() if closer == r"\\" else ""
            if end or len(cells) > 1 or cells[0]:
                rows.append(Row(cells, breaks, end))
            cells, breaks = [], [False]
            if not end:
                break
        self.take()
        self.white()
        if self.peek() != "{" or self.raw("{", "}")[1:-1].strip() != name:
            raise Unreadable(r"\begin{%s} without its \end" % name)
        return Environment(name, arguments, rows, "\n" in self.tex[begin:self.at])


def only_kind(nodes: List[Node]) -> str:
    """The kind of a formula that is one symbol, as = in \\overset{!}{=}; any other is ordinary."""
    if len(nodes) == 1 and isinstance(nodes[0], Symbol):
        return CHARACTERS.get(nodes[0].text) or KINDS.get(nodes[0].text[1:]) or "ord"
    return "ord"


def settle(nodes: List[Node], after_ampersand: bool = False) -> None:
    """Settles what a symbol is from what stands beside it, as TeX does (The TeXbook, appendix G, rules
    5 and 6): a binary operation with nothing to operate on is a sign, -x, or a plain symbol, (\\ast). A
    vertical bar, which TeX leaves ordinary, opens, closes or stands alone; the stack `bars` pairs
    them, with None for each bracket around them. After an alignment's &, amsmath puts {}."""
    bars: List[Optional[Node]] = []
    previous = "ord" if after_ampersand else None
    before: Optional[Node] = None
    nothing = (None, "bin", "sign", "rel", "open", "punct", "op", "lim", "fn", "quant", "infix", "row")

    def drop_open_bars() -> None:
        while bars and bars[-1] is not None:
            bars.pop().kind = "ord"

    for node in nodes:
        if node.kind in ("space", "thin", "style", "tag", "line"):
            continue
        if node.kind == "vert":
            text = node.body(False)[0]
            depth = next((i for i in range(len(bars) - 1, -1, -1)
                          if bars[i] is None or bars[i].body(False)[0] == text), -1)
            partner = depth >= 0 and bars[depth] is not None
            if not node.tail and (previous in nothing or not partner):
                node.kind = "open"
                bars.append(node)
            elif partner:
                while len(bars) > depth + 1:
                    bars.pop().kind = "ord"
                bars.pop()
                node.kind = "close"
            else:
                node.kind = "ord"
        elif node.kind == "open":
            bars.append(None)
        elif node.kind == "close":
            drop_open_bars()
            if bars:
                bars.pop()
        elif node.kind == "bin" and previous in nothing:
            node.kind = "sign"
        if node.kind in ("rel", "close", "punct", "row", "infix") and before is not None and before.kind == "bin":
            before.kind = "ord"
        previous, before = node.kind, node
    if before is not None and before.kind == "bin":
        before.kind = "ord"
    if nodes and isinstance(nodes[-1], Symbol) and nodes[-1].text == ":" and not nodes[-1].space:
        nodes[-1].kind = "stop"  # it ends the sentence, like a full stop
    while bars:
        bar = bars.pop()
        if bar is not None:
            bar.kind = "ord"


# == braces that do nothing ===========================================================================
# TeX sets a group as one ordinary atom. So its braces do nothing where it is all there is of an argument, a
# script or another group, as in \overset{{\mathrm{op}}}{\to}, or holds one ordinary atom, as in \inf {S},
# {F}_{n} and 1/{n^{a}}. Those of a{=}b, A/{\sim} and \sup {\{x\}} change a space, and those of {a + b} keep a
# line from breaking: they stay. So do those that matter to a font, to LaTeX or to MathJax alone, each named
# below: what goes was set the same by MathJax 3 and 4, by LaTeX and by LuaLaTeX (2026-12-27).
ACCENTS = words("hat widehat check tilde widetilde acute grave dot ddot dddot ddddot breve bar vec mathring")
ACCENT_RE = re.compile(r"\\(?:%s)(?![A-Za-z])" % "|".join(ACCENTS))
LINES = words("overline underline")
WORD_FONTS = words("mathbf mathit mathrm mathsf mathtt")
LETTER_FONTS = words("mathbb mathcal mathfrak mathscr")
# The commands that make an ordinary atom, as a letter is.
ATOMS = set(ACCENTS + LINES + WORD_FONTS + LETTER_FONTS + words("frac binom sqrt mathord"))
# Symbols that the layout takes for ordinary, but MathJax does not, or that are none.
UNSURE_RE = re.compile(r"\\(?:[vda]dots|surd|(?:math)?strut)\Z")
# The commands that put their argument into the formula around them, where its class shows. The others set it
# by itself, as a script is set.
SHOWN = set(words("""
    cancel bcancel xcancel enclose bbox mathmakebox boldsymbol bm pmb pmod pod mod cfrac
    underbrace overbrace underparen overparen lowparen
"""))
# The pairs that a math font sets closer together unless a brace stands between them: d f, 1/A, \mathrm{VA}.
KERNED_RE = re.compile(r"(?:d|\\partial) (?:[A-Za-z]|\\[a-z])|i j|/ (?:[AMNYZ]|\\Delta)|"
                       r"\\math(?:bf|it|normal|rm|sf|tt)\{[^{}]*\} |\\mathcal\{[A-Z]\} \\prime")
# What a brace kept apart: \alpha{b}, 1{2}, and .{5}, since MathJax reads .5 as one number.
TOUCHING_RE = re.compile(r"(?:[^\W_]{2}|\d\.|\.\d|\\[A-Za-z]+\\)\Z")


def without_idle_braces(tex: str) -> str:
    """The TeX without the braces that do nothing; where one kept two words apart, a space does. Once a pair
    is gone, one inside it may do nothing either, so it is done again until none is found."""
    while True:
        idle: List[Tuple[int, int]] = []
        idle_groups(Reader(tex).read(), idle)
        if not idle:
            return tex
        cuts = []  # each brace, with the white space inside it: $x$ and not $ x $ is left of ${ x }$
        for start, end in idle:
            cuts.append((start, WHITE_RE.match(tex, start + 1).end()))
            last = len(tex[:end].rstrip())
            cuts.append((last + (last < end and tex[last - 1] == "\\"), end + 1))
        out, start = "", 0
        for cut, after in sorted(cuts) + [(len(tex), len(tex))]:
            if start < cut:
                out += " " * bool(TOUCHING_RE.search(out + tex[start])) + tex[start:cut]
            start = max(start, after)
        tex = out


def idle_groups(nodes: List[Node], idle: List[Tuple[int, int]],
                lone: Optional[Callable[[List[Node]], bool]] = None, shown: bool = False) -> None:
    """Adds to `idle` the places of the braces that do nothing, in a list and in the lists inside it. `lone`,
    for a list that is an argument, a script or a group, says of a group that is all of it whether its braces
    do nothing; `shown`, that what stands beside the list in the formula sees into it."""
    for index, node in enumerate(nodes):
        for place, tail in enumerate(node.tail):
            # LaTeX sets the 2 of f'^{2} beside the prime.
            primes = [Symbol(r"\prime", "ord") for other in node.tail[:place] if other.mark == "'" and tail.mark == "^"]
            idle_groups(primes + (tail.nodes or []), idle, is_closed)
        if isinstance(node, Group):
            if index and nodes[index - 1].kind == "macro":
                continue  # it may be the argument
            if lone and len(nodes) == 1 and not node.tail:
                found = lone(node.nodes)
            else:
                found = is_idle(node, nodes[:index], nodes[index + 1:], lone is not None, shown)
            if found:
                idle.append(node.braces)
            idle_groups(node.nodes, idle, is_closed)
        elif isinstance(node, Fence):
            idle_groups(node.nodes, idle)
        elif isinstance(node, Environment):
            for row in node.rows:
                for cell in row.cells:
                    idle_groups(cell, idle)
        elif isinstance(node, Command) and not is_double_accent(node):
            name = node.name[1:]
            for letter, inner, _ in node.arguments:
                if letter == "O" and "]" in flat(inner):
                    continue  # braces keep it from closing the argument
                if name in SHOWN or letter == "m" and COMMANDS[name][1] == "base":
                    idle_groups(inner, idle, shown=True)
                elif letter == "l":
                    idle_groups(inner, idle, is_word if name in WORD_FONTS else is_letter)
                else:
                    idle_groups(inner, idle, is_plain)


def is_idle(group: Group, before: List[Node], after: List[Node], inside: bool, shown: bool) -> bool:
    """Whether the braces of a group among others do nothing: it holds one ordinary atom, which has scripts or
    may take those of the group. `inside`: the list is an argument, a script or a group."""
    if len(group.nodes) != 1 or not is_ordinary(group.nodes[0]):
        return False
    atom = group.nodes[0]
    if group.tail and (atom.tail or is_root(atom) or any(tail.mark not in "^_'" for tail in group.tail)):
        return False
    if shown and (atom.tail or not isinstance(atom, Symbol)):
        return False
    previous, following = (next((node for node in beside if node.kind not in ("space", "thin")), None)
                           for beside in (reversed(before), after))
    if previous is None:
        # LuaTeX moves the first letter of a script towards the letter that has the script.
        return not (inside and (atom.tail or is_command(atom, LINES))) and is_spaced(atom, following)
    while isinstance(previous, Group) and len(previous.nodes) == 1 and not previous.tail:
        previous = previous.nodes[0]
    if previous.kind == "style" or is_double_accent(previous):
        return False  # in \bf {x} it may be the argument; MathJax sets a = \displaystyle {b} with another space
    if atom.tail and KERNED_RE.match(previous.lines()[0] + " " + atom.lines()[0]):
        return False
    return is_spaced(atom, following)


def is_spaced(atom: Node, following: Optional[Node]) -> bool:
    """Whether MathJax sets the space after an atom as TeX does: it sets none between \\frac{1}{2} and \\log."""
    return (not is_command(atom, ["frac"]) or following is None
            or isinstance(following, Symbol) and following.kind in ("bin", "rel", "close", "punct", "stop"))


def is_command(node: Node, names: Iterable[str]) -> bool:
    return isinstance(node, Command) and node.name[1:] in names


def is_ordinary(node: Node) -> bool:
    """Whether TeX and MathJax both set an atom as an ordinary one, whether it stands in braces or not."""
    if isinstance(node, Symbol):  # not 12, whose scripts go to the 2
        return own_kind(node) == "ord" and bool(re.fullmatch(r"[^\W_]|\\[A-Za-z]+", node.text)) and not (
            UNSURE_RE.match(node.text))
    if not is_command(node, ATOMS):
        return False
    inner = node.arguments[-1].nodes
    if is_command(node, WORD_FONTS):
        return is_word(inner)
    if is_command(node, LETTER_FONTS):
        return is_letter(inner)
    if is_command(node, LINES):
        return holds_ordinary(inner)
    return not is_double_accent(node)


def is_closed(nodes: List[Node]) -> bool:
    """Whether nothing in a formula reaches past its braces, as a change of style or an \\over does, or the dots
    of amsmath, which are set by what comes next."""
    return bool(nodes) and nodes[-1].kind != "dots" and not any(
        node.kind in ("style", "infix", "row", "line", "tag") for node in nodes)


def is_plain(nodes: List[Node]) -> bool:
    """The same of one that is no operator where TeX sets it by itself."""
    return is_closed(nodes) and holds_ordinary(nodes) and not (len(nodes) == 1 and is_root(nodes[0]))


def holds_ordinary(nodes: List[Node]) -> bool:
    """Whether a formula has an ordinary atom. To MathJax, one without is the operator it holds, as in
    \\overline{=} and in \\overline{\\text{if} =}, for it counts a text as white space."""
    return any(is_ordinary(node) for node in nodes) or len(nodes) == 1 and nodes[0].kind == "text"


def is_word(nodes: List[Node]) -> bool:
    return bool(nodes) and all(isinstance(node, Symbol) and own_kind(node) == "ord" and not node.tail for node in nodes)


def is_letter(nodes: List[Node]) -> bool:
    return is_word(nodes) and len(nodes) == 1 and is_ordinary(nodes[0])


def is_root(node: Node) -> bool:
    """\\sqrt[n]{x}, which MathJax 3 sets off its place in \\frac{\\sqrt[n]{x}}{2} and before a script."""
    return node.lines()[0].startswith(r"\sqrt[")


def is_double_accent(node: Node) -> bool:
    """An accent over another, which amsmath sets, with the letter that comes next, by rules of its own."""
    return is_command(node, ACCENTS) and bool(ACCENT_RE.search(flat(node.children())))


def own_kind(node: Symbol) -> str:
    """What a symbol is by itself, whatever stands beside it: the - of -x is an operation."""
    return CHARACTERS.get(node.text) or CONTROL_SYMBOLS.get(node.text) or KINDS.get(node.text[1:]) or node.kind


# == the formula, printed ============================================================================
def gap(left: Node, right: Node, tight: bool) -> str:
    """The space between two neighbours."""
    before, after = left.lines()[-1], right.lines()[0]
    found = space_between(left, right, before, after, tight) or apart(before, after)
    if not found and ENDS_IN_WORD_RE.search(before) and after[:1].isalpha():
        return " "  # \alpha b is not \alphab
    return found


def space_between(left: Node, right: Node, before: str, after: str, tight: bool) -> str:
    one, other = left.kind, right.kind
    typed = " " if right.space else ""

    if before.endswith("\\ "):  # \<space> brings its own
        return ""
    if not before or not after:
        return typed
    if "row" in (one, other) or "infix" in (one, other) or other in ("tag", "mod") or one in ("tag", "line"):
        return " "
    if other in ("punct", "stop"):  # MathJax reads 2. as one number, and 2 . as two symbols
        return typed if other == "stop" and before[-1].isdigit() else ""
    if one == "open":
        return " " if left.worded and other != "close" else ""
    if other == "close":
        return " " if right.worded else ""
    if one == "punct":
        if other in ("thin", "space") and not right.worded:  # x,\ y
            return ""
        return "" if tight and not left.worded else " "
    if one == other == "rel" and not left.worded and not right.worded:
        return typed  # := and <= are typed as two
    for node, kind in ((left, one), (right, other)):
        if kind in ("rel", "bin"):
            return "" if tight and not node.worded else " "
    if "space" in (one, other):
        return " "
    if "thin" in (one, other):
        return "" if before.endswith(r"\!") or after == r"\!" else typed
    if one == "sign":
        return " " if left.worded and other not in ("open", "fence") else ""
    if "slash" in (one, other):
        return ""
    if one == "style" or other == "style":
        return typed
    if one == "quant":
        return "" if after.startswith("!") else " "
    opens = other == "open" or other == "fence"
    if one == "op" or one == "lim" and left.tail:
        return " "
    if one in ("fn", "lim"):
        if opens:
            return "" if re.match(r"(?:\\left|\\[Bb]igg?l?)?[(\[]", after) else typed
        return " "
    if other in ("op", "fn", "lim", "env", "dots") or one == "dots":
        return " "
    if one == "text":
        return " " if before.endswith(" }") or right.space else ""
    if other == "text":
        return " " if re.match(r"\\[a-z]+\{ ", after) else typed
    if other == "open" and one == "ord" and after.endswith(("(", "[")):
        return ""
    return typed


def flat(nodes: List[Node], tight: bool = False) -> str:
    """The nodes on one line."""
    out = ""
    for index, node in enumerate(nodes):
        if index:
            out += gap(nodes[index - 1], node, tight)
        out += node.lines()[0]
    return out.rstrip(" ") if not out.endswith("\\ ") else out


def script(nodes: List[Node]) -> str:
    return flat(nodes, tight=is_short(nodes))


def is_short(nodes: List[Node]) -> bool:
    """A script of a few symbols, k=1 or n+1 or i,j, reads best as one word."""
    operators = 0
    for node in nodes:
        if node.kind in ("bin", "rel", "punct"):
            if node.worded:
                return False
            operators += 1
        elif node.kind not in ("ord", "sign", "dots", "slash", "thin", "stop", "style", "macro"):
            return False
    return operators <= SHORT_SCRIPT


def holds_broken_grid(nodes: Iterable[Node]) -> bool:
    return any(isinstance(node, Environment) and len(node.lines(broken=True)) > 1 or holds_broken_grid(node.children())
               for node in nodes)


def braced(nodes: List[Node], broken: bool, tight: bool = False) -> List[str]:
    """An argument or a group: on one line, unless it holds a matrix that takes several."""
    if broken and holds_broken_grid(nodes):
        return ["{"] + [INDENT + line for line in layout(nodes)] + ["}"]
    return [in_braces(flat(nodes, tight))]


def in_braces(inner: str) -> str:
    return "{%s%s%s}" % (apart("{", inner), inner, " " if inner.endswith("\\") else "")


def apart(before: str, after: str) -> str:
    """The space between two braces that open one right after the other. Jekyll's Liquid, which reads a
    display before MathJax does, takes {{ for its own and everything up to }} out of the page."""
    return " " if before.endswith("{") and after.startswith("{") else ""


def layout(nodes: List[Node]) -> List[str]:
    """The nodes on as many lines as they take: the author's breaks where they read well, and a line
    of its own for an environment that takes several."""
    lines: List[List[Node]] = [[]]
    for node in nodes:
        line = lines[-1]
        if line and wraps(line, node):
            if is_block(node) and only_operators(line):
                if len(lines) == 1:  # = \\begin{cases} opens the formula
                    line.append(node)
                    continue
                lines[-2:] = [lines[-2] + line]  # x = and the block on the next line
            lines.append([])
        lines[-1].append(node)
    return [text for line in lines for text in printed(line)]


def printed(line: List[Node]) -> List[str]:
    """The nodes of one line, which is several where one of them is a block."""
    out = [""]
    for index, node in enumerate(line):
        body = node.lines(broken=True)
        if index:
            out[-1] += gap(line[index - 1], node, False)
        out[-1] += body[0]
        out += body[1:]
    return [text if text.endswith("\\ ") else text.rstrip(" ") for text in out]


def is_block(node: Node) -> bool:
    return isinstance(node, Environment) and len(node.lines(broken=True)) > 1


def only_operators(line: List[Node]) -> bool:
    return all(node.kind in ("rel", "bin", "sign", "space", "thin") for node in line)


def wraps(line: List[Node], node: Node) -> bool:
    """Whether the node begins a new line after these."""
    previous = line[-1]
    if "line" in (previous.kind, node.kind) or previous.kind == "row":
        return True
    if is_block(node):
        return previous.kind != "open"
    if node.kind in ("punct", "stop", "close", "tag", "mod"):
        return False
    closed = next((item for item in reversed(line) if item.kind not in ("punct", "stop")), None)
    if closed is not None and is_block(closed):
        return True
    dangling = previous.kind in ("rel", "bin", "sign", "open", "op", "fn", "lim", "quant", "style", "slash")
    return node.newline and not dangling and not only_operators(line)


def rows_of(rows: List[Row]) -> List[str]:
    """An alignment: a line a row, or the lines the author gave it. &= stays together."""
    out: List[str] = []
    for row in rows:
        lines = [""]
        for index, cell in enumerate(row.cells):
            while not index and cell and cell[0].kind == "line":  # \intertext, \hline
                out.append(cell[0].lines()[0])
                cell = cell[1:]
            inner = layout(cell) if cell else [""]
            if index:
                if row.breaks[index] and lines[-1]:
                    lines.append("")
                lines[-1] += "&" if not lines[-1] or lines[-1].endswith("{}") else " &"
                if inner[0] and cell[0].kind not in ("rel", "bin", "space"):
                    lines[-1] += " "
            lines[-1] += inner[0]
            lines += inner[1:]
        add_end(lines, row.end)
        out += lines
    return out


def grid(rows: List[Row]) -> List[str]:
    """A matrix or cases: a line a row, the columns in line."""
    table = [[flat(cell) for cell in row.cells] for row in rows]
    if any(node.kind == "line" or holds_broken_grid([node]) for row in rows for cell in row.cells for node in cell):
        return rows_of(rows)
    for column in range(max(map(len, table), default=0)):
        cells = [cells[column] for cells in table if len(cells) > column + 1]
        width = max(map(len, cells), default=0)
        if cells and width - min(map(len, cells)) <= COLUMN_PADDING:
            for line in table:
                if len(line) > column + 1:
                    line[column] = line[column].ljust(width)
    out: List[str] = []
    for cells, row in zip(table, rows):
        line = [" & ".join(cells).rstrip(" ") if not cells[-1].endswith("\\ ") else " & ".join(cells)]
        add_end(line, row.end)
        out += line
    return out


def add_end(lines: List[str], end: str) -> None:
    if end:
        lines[-1] += (" " if lines[-1] and not lines[-1].endswith(" ") else "") + end


# == the same result ==================================================================================
def signature(tex: str) -> List[str]:
    """The tokens TeX sees, each argument in braces whether it was typed with them or not: formulas of
    one signature are typeset alike. It is worked out from the text alone, not from the nodes the
    layout is printed from, so that a slip there shows here."""
    tokens = re.findall(r"\\[A-Za-z]+|\\.|\s+|.", tex, re.S)
    out: List[str] = []
    at = 0

    def ahead() -> str:
        """The next token that is not white space."""
        return next((token for token in tokens[at:at + 2] if not token.isspace()), "")

    def argument() -> None:
        if ahead() == "{":
            one()
        else:
            out.append("{")
            one()
            out.append("}")

    def one() -> None:
        nonlocal at
        blank = at < len(tokens) and tokens[at].isspace()
        at += blank
        if at >= len(tokens):
            raise Unreadable("a script or a command without its argument")
        token = tokens[at]
        at += 1
        if blank and out and re.fullmatch(r"[A-Za-z]{2}|\d{2}", out[-1] + token):
            out.append(" ")  # MathJax reads letters and digits that touch as one word
        out.append("\\ " if re.fullmatch(r"\\\s", token) else token)
        if token == "{":
            while ahead() != "}":
                one()
            one()
        elif token in ("^", "_"):
            argument()
        elif token == r"\\":
            for opening, closing in ("**", "[]"):  # at once, or it is the next row's
                if tokens[at:at + 1] == [opening] and closing in tokens[at:]:
                    end = tokens.index(closing, at) + 1
                    out[-1] += "".join(tokens[at:end])
                    at = end
        for letter in COMMANDS.get(token[1:], ("",))[0] if token.startswith("\\") else "":
            if letter == "t":
                text = words_in_braces()
                out.append(text)
            elif letter == "*":
                if tokens[at:at + 1] == ["*"]:
                    one()
            elif letter in "oO":
                if ahead() == "[":
                    while ahead() != "]":
                        one()
                    one()
            else:
                argument()

    def words_in_braces() -> str:
        """The argument of \\text, to the letter."""
        nonlocal at
        at += at < len(tokens) and tokens[at].isspace()
        start, depth = at, 0
        while at < len(tokens):
            depth += (tokens[at] == "{") - (tokens[at] == "}")
            at += 1
            if depth <= 0:
                break
        return "".join(tokens[start:at])

    while ahead():
        one()
    return out


# == the post ========================================================================================
class Unclosed(Exception):
    """A post whose dollars do not pair, at this offset; nothing in it can be told for sure."""

    def __init__(self, at: int, reason: str) -> None:
        super().__init__(reason)
        self.at = at


class Formula(NamedTuple):
    start: int  # of the TeX, after its opening dollars
    end: int
    display: bool  # a display with lines of its own; $$...$$ inside a line is not one
    indent: str = ""  # of the line a display opens on, as in a list item
    apart: bool = True  # whether a blank line stands before a display


# Not read for formulas. What stands in them keeps its length, so that offsets stay where they are.
PROTECTED = [
    re.compile(r"<!--.*?-->", re.S),
    re.compile(r"<(pre|code|script|style|textarea)\b.*?</\1\s*>", re.S | re.I),
    re.compile(r"\{%-?\s*(highlight|raw|comment)\b.*?%\}.*?\{%-?\s*end\1\s*-?%\}", re.S),
]
NOT_NEWLINE_RE = re.compile(r"[^\n]")
FENCE_RE = re.compile(r" {0,3}(`{3,}|~{3,})")
DISPLAY_OPENING_RE = re.compile(r"([ \t]*)\$\$")


def escaped(text: str, at: int) -> bool:
    start = at
    while start and text[start - 1] == "\\":
        start -= 1
    return (at - start) % 2 == 1


def closing_dollars(line: str, start: int) -> int:
    """Where the $$ that ends a display stands in a line: the last thing on it, or -1."""
    at = line.find("$$", start)
    while at >= 0:
        if not escaped(line, at) and not line[at + 2:].strip():
            return at
        at = line.find("$$", at + 2)
    return -1


def formulas(text: str) -> List[Formula]:
    """The formulas of a post's text, as _plugins/inline_math_preprocessor.rb finds them. The Math
    Preview plugin finds them alike (formulaRanges), which _tests/test_format_math.py checks."""
    for pattern in PROTECTED:
        text = pattern.sub(lambda match: NOT_NEWLINE_RE.sub("\x00", match.group()), text)
    found: List[Formula] = []
    fence = ""
    opened: Optional[Tuple[int, str, bool]] = None  # a display: where its TeX begins, its indentation ...
    at = 0
    line = ""
    for following in re.findall(r".*\n|.+", text):
        blank, line = not line.strip(), following
        start, at = at, at + len(line)
        if opened:
            end = closing_dollars(line, 0)
            if end >= 0:
                found.append(Formula(opened[0], start + end, True, *opened[1:]))
                opened = None
            continue
        if fence:
            if re.match(r" {0,3}%s{%d,}\s*\Z" % (re.escape(fence[0]), len(fence)), line):
                fence = ""
            continue
        opening = FENCE_RE.match(line)
        if opening:
            fence = opening.group(1)
            continue
        display = DISPLAY_OPENING_RE.match(line)
        if display:
            end = closing_dollars(line, display.end())
            opened = (start + display.end(), display.group(1), blank)
            if end >= 0:
                found.append(Formula(opened[0], start + end, True, *opened[1:]))
                opened = None
            continue
        found += [Formula(start + a, start + b, False) for a, b in formulas_in_line(line, start)]
    if opened:
        raise Unclosed(opened[0], "a $$ is not closed")
    return [formula for formula in found if "\x00" not in text[formula.start:formula.end]]


def formulas_in_line(line: str, offset: int) -> List[Tuple[int, int]]:
    found: List[Tuple[int, int]] = []
    at = 0
    while at < len(line):
        if line[at] == "`":
            ticks = re.match("`+", line[at:]).group()
            close = line.find(ticks, at + len(ticks))
            if close < 0:
                break  # the rest of the line is code to the preprocessor too
            at = close + len(ticks)
        elif line.startswith("$$", at) and not escaped(line, at):
            close = next((i for i in range(at + 2, len(line)) if line.startswith("$$", i) and not escaped(line, i)), -1)
            if close < 0:
                raise Unclosed(offset + at, "a $$ is not closed")
            found.append((at + 2, close))
            at = close + 2
        elif opens(line, at):
            segment = line.find("`", at)  # a formula does not reach over code
            limit = segment if segment >= 0 else len(line)
            close = next((i for i in range(at + 1, limit) if closes(line, i, limit)), -1)
            if close < 0:
                at += 1
            else:
                found.append((at + 1, close))
                at = close + 1
        else:
            at += 1
    return found


def opens(line: str, at: int) -> bool:
    return (line[at] == "$" and not escaped(line, at) and line[at - 1:at] != "$" and
            line[at + 1:at + 2] not in ("", "$") and not line[at + 1].isspace())


def closes(line: str, at: int, limit: int) -> bool:
    following = line[at + 1:at + 2] if at + 1 < limit else ""
    return (line[at] == "$" and not escaped(line, at) and line[at - 1] != "$" and following != "$" and
            not line[at - 1].isspace() and not following.isdigit())


# What LaTeX typesets in place of MathJax (_plugins/tikzcd_renderer.rb): a diagram, or a matrix of
# nicematrix, whose options and commands such as \Block{2-2}{A} have a syntax of their own.
DIAGRAM_RE = re.compile(r"\\begin\s*\{(tikzcd|tikzpicture|[pbBvV]?Nice(?:Matrix|Array)|NiceArrayWithDelims)\}"
                        r".*?\\end\s*\{\1\}", re.S)
# A formula has no words outside \text and its kin, and no Markdown. Where there are some, the dollars
# are those of two prices, or a $$ above is not closed and this is the text between two displays.
NOT_LETTERS_RE = re.compile(
    r"\\(?:%s|begin|end)\*?\s*(?:\[[^\]]*\]\s*)*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}|\\[A-Za-z]+|\\." % "|".join(
        name for name, (letters, _) in COMMANDS.items() if set(letters) & set("tnr")), re.S)
WORDS_RE = re.compile(r"(?<![A-Za-z])(?=[A-Za-z]{3}|[A-Za-z]+\s+[A-Za-z]{3})[A-Za-z]{2,}\s+[A-Za-z]{2,}(?![A-Za-z])"
                      r"|\A\s*[A-Za-z]{3,}[,.:;]?\s*\Z")
MARKDOWN_RE = re.compile(r"\$|(?:^|\s)\*\*[A-Za-z]|</[a-z]+>|<(?:span|div|strong|em)\b")
BLANK_LINE_RE = re.compile(r"\n[ \t]*\n")


def without_commands(tex: str) -> str:
    return NOT_LETTERS_RE.sub(" \x00 ", DIAGRAM_RE.sub(" \x00 ", tex))


def is_text(tex: str) -> bool:
    plain = without_commands(tex)
    return bool(WORDS_RE.search(plain) or MARKDOWN_RE.search(plain))


def is_between_displays(tex: str) -> bool:
    """Whether this is no display but what stands between two, as an earlier $$ is not closed."""
    plain = without_commands(tex)
    return bool(MARKDOWN_RE.search(plain) or WORDS_RE.search(plain) and BLANK_LINE_RE.search(tex))


# What Markdown reads at the start of a line. A display is read whole when a blank line stands before it;
# in a list item or right under a line of text, its lines are looked at one by one.
BLOCK_START_RE = re.compile(r"\s*[:>#]\s")
ITEM_START_RE = re.compile(r"\s*(?:[-+*:>#]|\d+[.)])\s|\s*\|")


def joined(lines: List[str], formula: Formula) -> List[str]:
    """The lines of a display, with none that Markdown would take for a list, a quotation or the like:
    such a line goes on the line before it."""
    starts = BLOCK_START_RE if formula.apart and not formula.indent else ITEM_START_RE
    if starts.match(lines[0] + " "):
        return [" ".join(line.strip() for line in lines)]
    out = lines[:1]
    for line in lines[1:]:
        if starts.match(line + " "):
            out[-1] += ("" if out[-1].endswith("\\ ") else " ") + line.lstrip()
        else:
            out.append(line)
    return out


def laid_out(tex: str, formula: Formula) -> str:
    """The TeX between a formula's dollars in the standard layout, white space beside them included. A
    line joined to another may let the next be joined too, so it is done again until nothing moves."""
    for _ in range(4):
        tex, before = laid_out_once(tex, formula), tex
        if tex == before:
            break
    return tex


def laid_out_once(tex: str, formula: Formula) -> str:
    nodes = Reader(tex).read()
    if not nodes:
        raise Unreadable("a formula with nothing in it")
    if not formula.display:
        out, trailing = flat(nodes), re.search(r"\s*\Z", tex).group()
        if out.endswith("\\ "):  # the space is the command's
            trailing = trailing[1:]
        return re.match(r"\s*", tex).group() + out + trailing
    lines = joined(layout(nodes), formula)
    if len(lines) == 1:
        return " %s " % lines[0]
    if any(line.strip() and column(line) < column(formula.indent + "$") for line in tex.split("\n")[1:]):
        raise Unreadable("lines that stand further left than its $$")  # they may be no part of a list item
    return "\n%s\n%s" % ("\n".join(formula.indent + line for line in lines), formula.indent)


def column(line: str) -> int:
    """How far in a line begins, a tab reaching to the next multiple of four as in Markdown."""
    expanded = line.expandtabs(4)
    return len(expanded) - len(expanded.lstrip())


def tokens(tex: str) -> List[str]:
    return [token for token in signature(tex) if token not in ("{", "}", " ")]


def same_result(old: str, new: str, display: bool) -> bool:
    return signature(old) == signature(new) and reading_key(old, display) == reading_key(new, display)


class Result(NamedTuple):
    text: str
    changed: int  # formulas laid out anew
    left: List[Tuple[int, str]]  # line and reason of what stays as written


MACROS = tex_macros.load()
# A script in braces twice, as x^{\op} is once its macro is written out: for the diagrams, which nothing else reads.
SCRIPT_TWICE_RE = re.compile(r"([_^]\s*)\{\s*(\{(?:[^{}\\]|\\.|\{(?:[^{}\\]|\\.)*\})*\})\s*\}", re.S)


def format_text(text: str) -> Result:
    """A post with its formulas laid out."""
    match = FRONT_MATTER_RE.match(text)
    start = match.end() if match else 0
    head, body = text[:start], text[start:]
    line_of = lambda at: text.count("\n", 0, start + at) + 1
    if "\r" in body:
        return Result(text, 0, [(1, "its lines end in a carriage return")])
    try:
        found = formulas(body)
        for formula in found:
            if formula.display and is_between_displays(body[formula.start:formula.end]):
                raise Unclosed(formula.start, "a $$ is not closed, here or before")
    except Unclosed as error:
        return Result(text, 0, [(line_of(error.at), "%s; the whole post stays as it is" % error)])

    pieces: List[str] = []
    left: List[Tuple[int, str]] = []
    changed, at = 0, 0
    for formula in found:
        old = body[formula.start:formula.end]
        written = tex_macros.expand(old, MACROS)  # a macro is an abbreviation, not a layout: no check
        new = written
        if DIAGRAM_RE.search(written):  # laid out by hand
            new = SCRIPT_TWICE_RE.sub(r"\1\2", written)
        elif formula.display or not is_text(written):
            try:
                if is_text(written):
                    raise Unreadable("words outside \\text")
                plain = without_idle_braces(written)
                new = laid_out(plain, formula)
                if tokens(written) != tokens(plain) or not same_result(plain, new, formula.display):
                    raise Unreadable("its tokens would change")
            except (Unreadable, RecursionError) as error:
                new = written
                left.append((line_of(formula.start), str(error)))
            if formula.display and "{{" in new:
                left.append((line_of(formula.start), "{{, which Liquid takes for its own: put a space between the two"))
        pieces += [body[at:formula.start], new]
        changed += new != old
        at = formula.end
    pieces.append(body[at:])
    new_body = "".join(pieces)

    # The new text must hold the same formulas between the same words.
    if changed and not reads_alike(body, found, new_body):
        return Result(text, 0, [(1, "its formulas would not be found again; the whole post stays as it is")])
    return Result(head + new_body, changed, left)


def reads_alike(body: str, found: List[Formula], new_body: str) -> bool:
    try:
        again = formulas(new_body)
    except Unclosed:
        return False
    return [f[2:] for f in found] == [f[2:] for f in again] and around(body, found) == around(new_body, again)


def around(body: str, found: List[Formula]) -> List[str]:
    edges = [0] + [edge for formula in found for edge in (formula.start, formula.end)] + [len(body)]
    return [body[edges[i]:edges[i + 1]] for i in range(0, len(edges), 2)]


# == the files =======================================================================================
def format_post(path: Path, write: bool) -> Tuple[str, Result]:
    """A post's text, and the same with its formulas laid out, which is written back unless `write` is
    off. The post's times stay, as scripts/sync_posts_front_matter.py keeps them."""
    data = path.read_bytes()
    stat = path.stat()
    old = data.decode("utf-8")
    result = format_text(old)
    if write and result.text != old:
        if path.read_bytes() != data:
            return old, Result(old, 0, [(1, "saved by an editor meanwhile; the whole post stays as it is")])
        path.write_bytes(result.text.encode("utf-8"))
        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    return old, result


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Set the TeX of the posts' formulas in one standard layout.")
    parser.add_argument("posts", nargs="*", type=Path, help="only these posts (default: every post)")
    parser.add_argument("--check", action="store_true", help="change nothing; exit 1 if a post would change")
    parser.add_argument("--diff", action="store_true", help="change nothing; show what would change")
    args = parser.parse_args(argv)

    changed = failed = 0
    for path in args.posts or post_paths(POSTS_ROOT):
        name = os.path.relpath(path, ROOT)
        try:
            old, result = format_post(path, write=not (args.check or args.diff))
        except Exception:  # whatever went wrong with one post, the others still have their turn
            print("%s:\n%s" % (name, traceback.format_exc()), file=sys.stderr)
            failed += 1
            continue
        if args.diff:
            sys.stdout.writelines(difflib.unified_diff(
                old.splitlines(keepends=True), result.text.splitlines(keepends=True), "a/" + name, "b/" + name))
        elif result.changed:
            print("%s: %s (%d formula%s)" % ("Would lay out" if args.check else "Laid out", name, result.changed,
                                             "" if result.changed == 1 else "s"))
        changed += bool(result.changed)
        for line, reason in result.left:
            print("Left as written: %s:%d: %s" % (name, line, reason), file=sys.stderr if args.diff else sys.stdout)
    return 1 if failed or args.check and changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
