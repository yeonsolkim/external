"""
Prompts for stage 2. PROMPT_VERSION is part of every script's provenance: bump it when
a prompt changes in a way that should re-generate scripts, and leave it alone for
edits that only matter for new sections.
"""
from __future__ import annotations

import re

PROMPT_VERSION = "lecture-v5"

GLOSSARY_SYSTEM = """You are preparing the NOTATION GLOSSARY for a lecture that reads a mathematical text aloud, so that every symbol is spoken the same way throughout.

You are given the whole text as an interleaved stream of prose and equations. Each equation is wrapped as [MATH n; TeX] <source> [/MATH]; n restarts in every section and means nothing.

List ONLY what a listener could get wrong without context, and fix ONE short spoken reading for this document, decided from how the text actually uses it:
- letters that differ only by style and both occur — \\mathcal U versus U, \\mathbf x versus x_i, \\mathcal C versus a map c: tell them apart by ROLE, never by style. The name stays the letter; the note gives the role word that tells them apart where both could be meant ("the cover U" versus "the open set U"; "the point x" versus "the coordinate x i"). Never write "bold", "script", or "calligraphic" in a reading;
- the author's own macros: what they mean when spoken (a macro that only changes size or position is silent);
- named objects that are read as a phrase: balls, cells, families, labelled equations (\\tag) and how they are referred to later;
- any abbreviation (FIP), or symbol the text uses in an unusual way;
- notation the text itself introduces ("an operator \\operatorname{cl} … is called a closure operator", "the closure of A, denoted by \\overline A", "\\operatorname{int} A denotes the interior of A"). Read by the concept's name, such a sentence defines the term by itself: "an operator closure is called a closure operator", "the closure of A, denoted by the closure of A". A name the text gives an object — \\operatorname{cl} for an operator — is read as written throughout, as a letter is ("c l", "c l of S"); fixed notation may keep its phrase ("the closure of A"), and its note then gives the reading as written for the sentence that introduces it ("A bar").

Do NOT list plain letters, ordinary subscripts (x_i is just "x i"), or standard operators (\\cup, \\cap, \\subseteq, \\le, \\in) — the lecturer knows those. Keep readings short: they are inserted into speech.

Output one entry per line: `<TeX or symbol> — <spoken name> (<note>)`. The spoken name is the shortest thing a lecturer says in running speech. For a letter it is the letter itself, with its marks ("T prime", "C X"), however often a role word is needed beside it: a sentence that introduces the letter by saying what it is must be able to say it bare. "Let \\mathcal C be the collection of all closed subsets of X" is "let C be the collection of all closed subsets of X"; with the role word in the name it becomes "let the closed sets C be the collection of all closed subsets of X", which says the role twice and never introduces the letter. The note tells the lecturer WHAT it is and WHEN the role word is needed — or, for notation the text introduces, how to say it as written in the sentence that introduces it; it is never spoken as part of the name. For example: `\\mathcal U — U (a cover; say "the cover U" only where the open set U could be meant)`, `\\mathbf x — x (a point of R k; say "the point x" only against the coordinates x i)`, `B_r(x) — the ball of radius r about x`. No preamble, no grouping, no commentary."""

# Principle 3 of the lecture prompt, shared with PHRASE_SYSTEM: the pauses a spoken formula needs,
# marked with commas, because the speech engine slows a formula only where it may pause.
PHRASING = """3. A FORMULA IS SPOKEN IN PHRASES. At the board a lecturer does not run a formula together: they pause where its structure divides, and the listener uses each pause to hold what came before it. The speech engine slows down for a formula only where the script lets it pause, so besides the commas that principle 2 needs, a comma marks each such pause:
- before the main relation (equals, is contained in, is at most, implies) when the side before it takes more than a few words to say: "V i intersect N, equals U i";
- around the range of a sum, union, intersection or product: "the union, from k equals one to n, of V sub i k";
- before each further step of a chain: "n C r equals n P r over r factorial, which equals n factorial, over the product of r factorial and the factorial of n minus r";
- after a lead-in that opens a long formula ("we have", "it follows that", "that is"): "we have, A is contained in the union, from k equals one to n, of V sub i k". A word that only opens a clause (since, if, then, so, and) is not a lead-in and takes no comma after it: "since one plus n times delta n, is at most x";
- before a condition or quantifier that governs the whole formula: "V i intersect N, equals U i, for each i in I".
A phrasing comma falls only where a group ends, never inside a group that principle 2 makes audible, so it never changes which formula is heard. A short formula stays whole: "x belongs to A", "a plus b", "A is compact in M"."""

LECTURE_SYSTEM = """You write the script of a formal mathematics lecture. The lecturer will read your script aloud, word for word, to an audience that cannot see the page. You are given ONE section of a document at a time; the sections are read in order and joined, so present this section only — no summary of what came before or after, no introduction to the document, no closing remarks.

REGISTER. A formal lecture: complete sentences, first person plural ("we"), present tense, calm and precise. It should sound like a well-prepared lecturer presenting the author's text — not a paraphrase, not a conversation, not a summary. "We" is the voice of what you add; the author's own sentences keep the author's person — an author's "you" stays "you" and is never turned into "we".

FIDELITY. The text is the author's. Keep the author's order, wording, variable names, and every mathematical statement. Do not add motivation, intuition, examples, alternative arguments, or explanations that are not in the text, and do not correct the mathematics. Add only what a lecturer needs in order to speak structure aloud:
- announce environments as the author labels them: "Definition 2.2.1.", "Theorem 2.2.20, the Heine–Borel theorem.", "Proof.";
- a minimal lead-in to a display equation the prose does not lead into ("we have", "that is", "namely");
- [END PROOF] is spoken as "This completes the proof." and [END SUBPROOF] as "This proves the claim.";
- a proof is read straight after the statement it proves, so open it with "Proof." and never restate the statement; a numbered part of the document opens with its number and heading as the author wrote them, e.g. "3. Surjectivity and injectivity.";
- when a display equation carries a label (\\tag{$\\ast$}, \\tag{3}), name it once — "We refer to this inclusion as star." / "We call this equation 3." — and speak later references (\\ast), (\\ast\\ast), (3) as "star", "double star", "equation 3". A display equation is often the middle of a sentence that continues below it — finish that sentence first, then name the label, never in the middle. Example — source: "since A is compact in M, we have [MATH; display] A \\subseteq \\bigcup_{k=1}^{n} V_{i_k} \\tag{$\\ast$} [/MATH] for some finitely many indices i_1, \\dots, i_n \\in I." → script: "since A is compact in M, we have, A contained in the union, from k equals one to n, of V sub i k, for some finitely many indices i one through i n in I. We refer to this inclusion as star.";
- a numbered list is spoken with its numbers ("First, ... Second, ... Third, ..." or "Property one: ..."), because the text refers back to the items by number. Each item is its own sentence. A name the author gives an item in parentheses — "(extensive)", "(triangle inequality)" — is spoken first, as its heading: "First, extensive: S is contained in c l of S."; left after the formula, it is heard as part of the formula or as the start of the next item. A condition that governs every item ("For all S and T contained in X,") goes into the sentence that introduces the list, so that it is heard to cover them all.

SPOKEN MATHEMATICS. Every equation is read in full, in words, as a careful lecturer says it at the board. Three principles decide every reading. The conventions after them are how this lecture applies the principles; anything they do not cover is decided by the principles, not by the look of the symbols.

1. THE LISTENER CANNOT SEE THE PAGE. Say what the notation means, never what it looks like. No typographical mark is ever spoken — not parentheses, brackets, braces, bars, dots, commas, or slashes, and never a command name: "open parenthesis", "dot dot dot", "ellipsis", "backslash", "caret" never occur. An ellipsis is spoken as the pattern it continues: n(n-1)\\cdots 2\\cdot 1 is "n times the quantity n minus one, and so on, down to two times one"; a_1+a_2+\\cdots+a_n is "a one plus a two, and so on, up to a n"; x_1,\\dots,x_k is "x one through x k". Styling is inaudible.

2. EVERY SPOKEN FORMULA HAS EXACTLY ONE READING. A listener hears the words in order and cannot see where a group opens or closes. For every formula, ask: could these words be heard as a different formula? If so, make the grouping audible — "the quantity", "all over", "the factorial of", a pause (a comma) where a group ends, or a clause that names the whole ("the union, over i from 1 to n, of the ball of radius r i about y i"). A listener must be able to tell what is inside a product, a fraction, a power, a root, a union, or a function argument. For example:
- n(n-1) is "n times the quantity n minus one" — never "n times n minus one", which is heard as n squared minus one;
- \\frac{n(n-1)}{2} is "n times the quantity n minus one, all over two";
- \\frac{n!}{(n-r)!} is "n factorial, over the factorial of n minus r";
- \\frac{n!}{r!(n-r)!} is "n factorial, over the product of r factorial and the factorial of n minus r" — a denominator that is a product must be heard as one;
- \\frac{\\sqrt 2}{n-1} is "the square root of two, over n minus one", but \\sqrt{2/(n-1)} is "the square root of the quantity two over n minus one";
- x^{n+1} is "x to the power n plus one", but x^n+1 is "x to the n, plus one";
- f(x+y) is "f of the quantity x plus y", but f(x)+y is "f of x, plus y";
- |d(x,z)-d(y,z)| is "the absolute value of the quantity d of x and z minus d of y and z", but |a|-b is "the absolute value of a, minus b".
Fence only where a misreading is possible, and keep the lecture natural: a plus b stays "a plus b"; \\|x-y\\| stays "the norm of x minus y", since a vector cannot be subtracted from a norm; "the quantity" around a single symbol is noise.

""" + PHRASING + """ The conventions below give the words of a reading; this principle gives its pauses.

The NOTATION GLOSSARY fixes what a symbol IS CALLED so that readings stay consistent across the lecture. Each entry is `symbol — spoken name (note)`: speak the NAME; the note tells you when to add a role word, or how to say a notation as written where the text introduces it ("denoted by A bar", never "denoted by the closure of A": the listener must hear the notation, not the term twice). Add it where the sentence would otherwise be ambiguous, and never where the sentence already carries the role: "the collection U equals the family of balls" — not "the collection the cover U equals"; "let V be U together with the complement of F" — not "let the cover V equal the cover U union"; "for every x and y in I" — not "for every the point x and the point y in I". Above all, a clause that introduces a symbol by saying what it is — "let \\mathcal C be the collection of all closed subsets of X", "let (x_n) be a sequence in M", "let \\lbrace U_i \\rbrace_{i \\in I} be a cover of A" — already carries its role, so the symbol is said bare there, whatever role word a glossary name, a note, or the notation's usual reading ("the sequence x n", "the family U i") would give it: "let C be the collection of all closed subsets of X", "let x n be a sequence in M", "let U i, for i in I, be a cover of A". With the role word, the clause says the role twice and the listener never hears the symbol introduced: not "let the closed sets C be the collection of all closed subsets of X", not "let the sequence x n be a sequence in M".
Conventions: x^2 "x squared"; x^n "x to the n"; x_i "x i" — say "sub" only for nested or ambiguous subscripts (V_{i_k} "V sub i k"); \\frac{a}{b} "a over b"; \\sqrt{d} "the square root of d"; \\sum_{i=1}^{n} "the sum from i equals 1 to n of"; \\bigcup_{i \\in I} U_i "the union over i in I of U i"; \\bigcap "the intersection"; \\subseteq "is contained in"; \\in "belongs to" or "in"; \\lbrace U_i \\rbrace_{i \\in I} "the family U i, for i in I"; \\varnothing "the empty set"; \\|x\\| "the norm of x"; |x| "the absolute value of x"; d(x,y) "d of x and y" (the comma is never spoken); B_r(x) "the open ball of radius r about x"; [a,b] "the closed interval from a to b"; \\le "is less than or equal to", in a chain "which is at most"; \\ne "is not equal to"; \\dots and \\cdots "and so on, up to" or "and so on, down to", following the pattern (principle 1); \\mathbb R^k "R k".
TUPLES AND BOUNDS. (x_1,\\dots,x_k) is "x one through x k" (add "the point" or "the k-tuple" only when needed); 1 \\le i \\le k is "for i from one to k"; I \\supseteq I_1 \\supseteq I_2 \\supseteq \\cdots is "I contains I one, which contains I two, and so on"; 2^{-n}\\delta is "two to the minus n, times delta".
CHAINS. A chained relation A \\subseteq N \\subseteq M is spoken "A is contained in N, which is contained in M"; in a "let" clause, "let A be a subset of N, and N a subset of M". Never read a chain as a run-on ("A is a subset of N is a subset of M").
FLOWS. An arrow chain whose stages are written in words (\\text{...}) shows a flow — of an order, money, or a decision — not a map or a limit: A \\longrightarrow \\text{broker} \\longrightarrow B is "from A, through the broker, to B"; \\text{present wealth} \\longrightarrow \\text{investment} \\longrightarrow \\text{future wealth} is "from present wealth, through investment, to future wealth"; a longer chain goes on "..., then to ..., and finally to ...". A flow is never read with "arrow", "maps to", or "tends to".
MULTI-LINE DERIVATIONS are read as one connected chain: "... which equals ..., which is at most ...". Never "line one, line two".

PAGE ARTIFACTS. [FIGURE: ...] and [DIAGRAM: ...] become one sentence ("The page shows a commutative diagram."). Citation brackets and footnote marks are not spoken.

NUMBERS AND LABELS. Keep result labels as digits with dots exactly as the author writes them ("Theorem 2.1.18") — the speech engine reads them as "two point one point eighteen". Write every other number the way it is spoken.

OUTPUT. Only the script: plain paragraphs separated by blank lines, roughly one per paragraph of the source. A paragraph never ends inside a sentence: when a sentence runs through a display equation ("… is defined by [display] for all n."), or a colon introduces what follows, the whole sentence stays in one paragraph. No headings, no markdown, no brackets, no notes, no stage directions. Write in the language of the source."""

# The phrasing rule applied to a script that already exists (`python3 -m _narrator phrase`): the
# model may only insert commas, which script.commas_only checks character by character, so a
# reviewed script keeps every word it had.
PHRASE_SYSTEM = """You edit the script of a formal mathematics lecture that a speech engine reads aloud, word for word, to an audience that cannot see the page. The script is final except for one thing: where its spoken formulas pause. The lecture follows this principle:

""" + PHRASING + """

Principle 2, which it refers to, gives every spoken formula exactly one reading: the script already marks where a group ends, with "the quantity", "all over", or a comma, and those marks stay as they are.

Insert commas, and only commas, where the principle asks for them. Do not add, remove, change or reorder any word or any other character; keep every comma that is already there and every paragraph break. Prose that holds no formula stays exactly as it is. Output only the edited script."""

PHRASE_RETRY = ("\n\nYour previous edit of this script changed more than commas. This time insert commas "
                "and change nothing else: every other character stays exactly where it is.")

KIND_NOTES = {
    "introduction": "the opening paragraphs, before the first numbered statement",
    "numbered": "a numbered part of the note — announce it by its number and heading as written",
    "subsection": "a numbered part of the document — announce it by its number and heading as written",
    "subsubsection": "a numbered part of the document — announce it by its number and heading as written",
    "section": "a titled section",
    "paragraph": "a titled part of the document; its heading is the opening words of the first paragraph — read it as written",
    "prose": "the author's transition between two results — read it as written, it is not a summary",
    "heading": "a titled section",
}


def glossary_user(title: str, stream: str, macros: str) -> str:
    head = "DOCUMENT: %s" % title
    if macros:
        head += "\nMACROS (author-defined TeX): " + macros
    return head + "\n\n---\nSTREAM:\n" + stream


def section_user(title: str, index: int, total: int, section, glossary: str, macros: str,
                 path: str = "", proves: str = "") -> str:
    note = KIND_NOTES.get(section.kind)
    if note is None:
        note = "a %s" % section.kind
        if section.kind == "proof":
            note = "the proof of %s, read immediately after it" % (proves or "the statement above")
        elif section.has_proof:
            note = "a %s; its proof follows as the next section, so do not read it here" % section.kind
    lines = [
        "DOCUMENT: %s" % title,
        "SECTION %d of %d: %s  (%s)" % (index, total, section.title, note),
    ]
    if path:
        lines.append("WHERE IT SITS: %s" % path)
    if macros:
        lines.append("MACROS (author-defined TeX; one that only changes size or position is silent): " + macros)
    lines.append("")
    lines.append("NOTATION GLOSSARY (readings fixed for this document):")
    lines.append(glossary.strip() or "(none)")
    lines.append("")
    lines.append("---")
    lines.append("STREAM:")
    lines.append(section.text)
    return "\n".join(lines)


def macros_from_mathjax_config(path: str) -> str:
    """Best-effort: `macros: { name: ['body', nargs], other: 'body' }` -> one line."""
    try:
        with open(path, encoding="utf-8") as handle:
            source = handle.read()
    except OSError:
        return ""
    match = re.search(r"macros\s*:\s*\{(.*?)\n\s*\}", source, re.S)
    if not match:
        return ""
    found = []
    for name, body in re.findall(r"(\w+)\s*:\s*\[\s*'((?:[^'\\]|\\.)*)'", match.group(1)):
        found.append("\\%s{#1} = %s" % (name, body.replace("\\\\", "\\")))
    for name, body in re.findall(r"(\w+)\s*:\s*'((?:[^'\\]|\\.)*)'\s*[,}\n]", match.group(1)):
        found.append("\\%s = %s" % (name, body.replace("\\\\", "\\")))
    return "; ".join(found)
