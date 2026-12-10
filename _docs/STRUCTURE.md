# Document structure — the contract

How a post's Markdown becomes structured HTML, and what every consumer (CSS, `main.js`,
`_narrator/`) may rely on. **This file is the contract**: the Jekyll plugin
`_plugins/document_structure.rb` produces it, everything else reads it.

The model mirrors a LaTeX document. Sectioning commands nest; theorem-like environments
are numbered units inside a section; a proof is a *sibling* of the statement it proves,
as `\begin{proof}` is in LaTeX, and carries a pointer back to it.

## 1. Mapping

| LaTeX | Markdown you write | HTML |
|---|---|---|
| `\section{T}` | `## T` | `<section class="doc-section" data-doc="section">` + `<h2>` |
| `\subsection{T}` | `### T` | `<section class="doc-section" data-doc="subsection">` + `<h3>` |
| `\subsection{T}` (run-in, numbered) | `**3. T.**` | `<section class="doc-section" data-doc="subsection" data-number="3">`, label `role="heading"` |
| `\subsubsection{T}` | `**3.1. T.**` | same, nested under `3.` |
| `\paragraph{T}` (run-in, unnumbered) | `**T.**` | `<section class="doc-section doc-section--run-in" data-doc="paragraph">`, label `role="heading"` |
| `\begin{theorem}` … | `**Theorem 1.3.3.** …` | `<section class="math-environment math-environment--theorem" data-doc="theorem">` |
| `\begin{exercise}` … | `**1.** …` under `## Exercises` or at the start of a post titled `Exercises` | `<section class="math-environment math-environment--exercise" data-doc="exercise">` |
| `\begin{theorem}[N]` … | `**Theorem 1.1.6 (N).** …` | same, `data-name="N"`; in the label, `<span class="math-statement-name">(N)</span>` |
| `\begin{proof}` … `\qed` | `*Proof.* … $\square$` | `<section class="math-environment math-environment--proof" data-proves="…">` |
| `\begin{enumerate}` | `1. …` | `<ol>` (unchanged) |
| a diagram or a matrix of nicematrix in display math | tikzcd block, `$$…\begin{pNiceMatrix}…$$` | `<figure class="commutative-diagram">` (unchanged) |
| `\begin{figure}` + `\caption{T}` | the block, then `**Figure 1.1.1.** T` | `<figure class="captioned-figure" data-number="1.1.1">`: the diagram, now a `<div class="commutative-diagram">`, and a `<figcaption>` |
| `\begin{equation}` + `\tag` | `$$…\tag{…}$$` | display math (unchanged) |
| `\ref{…}` | `Theorem 1.3.3` in prose | `<a class="math-ref-link">` (unchanged, `main.js`) |
| `\bibliography` | `## References` | `<ol class="reference">` (unchanged), in its heading's section `#unit-references`, moved after the footnotes |
| `\footnote{…}` | `text[^1]` … `[^1]: …` | `<sup id="fnref:1">` in the text; `<div class="footnotes">` at the end of the body, outside every section; only the references follow it |

Everything in the "unchanged" rows keeps working exactly as before; the plugin only adds
wrappers around them. One block changes place: the References section goes after the
footnotes, as endnotes are printed before the bibliography.

## 2. Recognising units

In every post, whatever its category: a grammar post's `**2.1. Remoteness.**` is a run-in
subsection exactly as a mathematics post's is. Bold text that matches none of the openers
below — a dictionary headword such as `**can**` — stays ordinary emphasis.

| unit | opener, as the first thing in a paragraph | pattern |
|---|---|---|
| numbered section | `**3. Surjectivity and injectivity.**` | `\d+(\.\d+)*\.` then an optional title |
| environment | `**Theorem 1.3.3.**`, `**Definition 2.2.1.**`, `**Remark.**`, `**Theorem 1.1.6 (Multiplication rule).**` | one of the kinds below, an optional number, an optional name in parentheses |
| proof | `*Proof.*`, `*Subproof.*`, `*Solution.*` | italic, optional trailing number |
| run-in heading | `**Span as the smallest containing subspace.**` | bold, ends in a period, none of the above, and not ending in a number |

The run-in heading is tried last, so every labelled opener wins over it. A bold label that
ends in a number — `**A1.**`, `**Question 1.**` — is an environment of a kind not listed
below, not a heading, and stays ordinary emphasis until its kind is added. Inside a proof
that runs to its QED, a run-in heading (`**Existence.**`) is a step of that proof and opens
nothing.

Kinds (as counted in the corpus): Definition 103, Theorem 66, Exercise 30, Example 15,
Proposition 13, Corollary 8, Remark 7, Axiom 7, Lemma 6, Principle 2, Notation 1, Rule 1.

An exercise may use just a bold integer and a period: `**1.**`. Under an `Exercises`
heading, or before the first heading in a post titled `Exercises`, this is an Exercise
environment and keeps its `exercise-1` id and proof association. A numbered title such as
`**1. Hints.**`, or a bare number outside that context, still introduces a section.

An environment may carry a name, written inside the label as the optional argument of
`\begin{theorem}[…]`: `**Theorem 1.1.6 (Multiplication rule).**`. The name runs from the
first parenthesis to the last, so it may hold parentheses and math of its own. It becomes
`data-name`, and in the label it is wrapped so that only the name leaves the bold — the
number and the final period stay bold, as amsthm sets the note:

```html
<strong class="math-label-anchor" id="theorem-1-1-6">Theorem 1.1.6
  <span class="math-statement-name">(Multiplication rule)</span>.</strong>
```

The older form, the name after the label (`**Theorem 2.2.20** (Heine–Borel theorem).`), is
still read for `data-name`, and `main.js` marks its name on the page; write new names in the
label. A label with a name is an environment, never a run-in heading.

A **caption** is the paragraph right under a diagram, with one blank line between them, that
opens with a bold `**Figure 1.1.1.**`. The two become one figure; what follows the label goes
into a `<span class="figure-text">`, and nothing need follow it (`**Figure 1.1.1**`). Under
anything else such a paragraph stays a paragraph, with a build warning. Figures are numbered on
their own, as AMS numbers them, so a bare `1.1.1` in prose is always a statement's: a figure is
cited as `Figure 1.1.1`, and every numbered figure should be.

**Numbers are read, never generated.** You write `Theorem 1.3.3.`; the plugin takes that
string verbatim for the id and the narration. It only *checks* — a number that does not
continue its neighbours produces a build warning, never a renumbering. Cross-references in
prose therefore always match what is printed.

## 3. Where a unit ends

- A **section** ends at the next section of the same or a shallower level, at the next
  `h2`–`h6`, or at the end of the post. Environments, prose, figures and lists in between
  belong to it.
- A **run-in heading** is the lowest sectioning level: it nests inside the section it sits
  in and ends at the next run-in heading, any numbered section, the next `h2`–`h6`, or the
  end of the post. It closes any open environment or proof, even one a display equation
  would otherwise have bridged into the heading's paragraph.
- An **environment** ends at the QED marker when it has one (`data-environment-end`, from
  `$\square$` / `$\blacksquare$` / `\tag*{\(\square\)}`), otherwise at the next opener or
  at a paragraph that is not a continuation. Continuations are the existing blank-line
  markers `post-structural-continuation` (two blank lines) and `post-explicit-entry-break`
  (three or more), emitted by `_plugins/post_entry_breaks.rb`.
- A **proof** ends at its QED marker, else like an environment.
- A **captioned figure** is a float: it ends an environment as a plain paragraph does, and the
  paragraph after it is a new one. A proof that runs to its QED keeps it. A diagram without a
  caption is display math, and bridges as it does.

## 4. Identifiers — stable, and never renamed silently

| unit | id | on which element |
|---|---|---|
| environment | `theorem-1-3-3` — kind, lowercased, plus the number with `.`→`-` | the **label** (`<strong class="math-label-anchor">`), exactly as `main.js` does today |
| proof | `proof-theorem-1-3-3`, else `proof-N` | the label (`<em class="math-proof-marker">`) |
| numbered section | `sec-3`, `sec-3-1` | the label |
| heading section | the heading's kramdown id (`references`) | the `<h2>` |
| run-in heading | `par-` + the title's slug (`par-span-as-the-smallest-containing-subspace`), `-2`, `-3`… on a repeat | the label |
| captioned figure | `figure-1-1-1` | the label (`<strong class="figure-label">`); `unit-figure-1-1-1` on the `<figure>` |
| section wrapper | `unit-<id of its label/heading>` | the `<section>` |

The label keeps the id it has today, so every existing permalink, cross-reference and
podcast chapter link keeps resolving. The wrapper gets a derived id so both "jump to the
statement" and "select the whole unit" are addressable. A run-in heading has no number to
read, so its id follows its title, as a kramdown heading id does: retitling it renames it.

## 5. Headings without changing how the page looks

A run-in numbered title stays inside its paragraph — moving it out would change the layout
— and gets heading semantics through ARIA, which is what ARIA is for:

```html
<p class="math-environment__paragraph">
  <strong class="math-label-anchor doc-heading" id="sec-3"
          role="heading" aria-level="3">3. Surjectivity and injectivity.</strong>
  Let <span class="math-inline">\(f:X\to Y\)</span> be a function. …
</p>
```

Screen readers and the outline see a level-3 heading; the page looks exactly as before.
Switching later to a block heading is then a CSS-only decision.

An unnumbered run-in heading is marked the same way, one level below the section it sits
in: `aria-level="2"` in the body (beside `## Exercises`), `3` under an `##` heading, `4`
under `**3. T.**`. A run-in heading, numbered or not, groups statements and prose, so its
wrapper is laid out like an `##` section's — its first paragraph, the one that carries the
heading, flush, the rest indented (`.doc-section` in `post.css` and `main.js`). Only an
environment's or a proof's paragraphs are flush by default.

## 6. The shape produced

```html
<div class="post-body" data-post-domain="mathematics" data-semantic-units="true">
  <section class="doc-section" data-doc="subsection" data-number="3" id="unit-sec-3">
    <p class="semantic-paragraph math-environment__paragraph">
      <strong class="math-label-anchor doc-heading" id="sec-3" role="heading" aria-level="3">3. …</strong> …
    </p>
    <figure class="commutative-diagram">…</figure>

    <section class="semantic-unit math-environment math-environment--proposition math-statement-italic"
             data-doc="proposition" data-environment-kind="Proposition" data-number="1"
             id="unit-proposition-1" aria-labelledby="proposition-1">
      <p class="math-environment__paragraph">
        <strong class="math-label-anchor" id="proposition-1">Proposition 1.</strong> …
      </p>
      <ol>…</ol>
    </section>

    <section class="semantic-unit math-environment math-environment--proof"
             data-doc="proof" data-proves="proposition-1" id="unit-proof-proposition-1">
      <p class="math-environment__paragraph">
        <em class="math-proof-marker" id="proof-proposition-1">Proof.</em> …
        <span class="qed" data-environment-end="proof">…</span>
      </p>
    </section>
  </section>
</div>
```

## 7. Who does what, after the change

- **`_plugins/document_structure.rb`** (new, `:post_convert`): all of the above.
- **`assets/js/main.js`**: keeps every presentational pass — soft line breaks, display-math
  continuations, section-opening paragraphs, label gaps, reference links, scrollable
  tables. Its `groupMathEnvironments` pass is deleted: the wrappers now arrive from the
  server. `addAnchorTargets` becomes a no-op guard (ids already exist).
- **`assets/css/post.css`**: selectors written as `.post-body > X` must also match inside
  a section wrapper. The file already uses `:is(.post-body, .math-environment) > …` in
  places; the rest follow that pattern.
- **`_narrator/skeleton.py`**: walks the tree instead of matching bold text. Its regexes
  (`ENV_RE`, `NUMBERED_RE`), the domain gate and the prose-splitting heuristics go away.

## 8. What the narrator gets

Each unit becomes a section with `parent`, `kind`, `number`, `title` and, for a proof,
`proves`. Because the page's audio is one timeline, a parent's range is exactly the span
of its children — so a subsection heading, a statement and a proof are all separately
playable with no extra synthesis. A statement and the proof that follows it form one
**play group**: clicking the statement plays both, clicking `Proof.` plays only the proof.
