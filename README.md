# External

[![Build & Deploy](https://img.shields.io/github/actions/workflow/status/yeonsolkim/external/pages.yml?branch=main&label=Build%20%26%20Deploy&labelColor=2f3e4a)](https://github.com/yeonsolkim/external/actions/workflows/pages.yml)
[![Content License: CC BY-NC-SA 4.0](https://img.shields.io/badge/Content%20License-CC%20BY--NC--SA%204.0-5b5bd6?labelColor=2f3e4a)](https://yeonsolkim.com/license/)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-567482?labelColor=2f3e4a)](LICENSE)

Undergraduate mathematics as I understand it: expository articles with my own
interpretations and views, published at [yeonsolkim.com](https://yeonsolkim.com/),
a Jekyll site typeset like a LaTeX PDF.

## Development Notes

### Diagrams

Posts can use a `tikzcd` environment inside display-math delimiters. Do not add
a document class, package imports, or a `document` environment to the post:

````markdown
$$
\begin{tikzcd}
A \arrow{r}{f} \arrow[swap]{dr}{g\circ f} & B \arrow{d}{g} \\
 & C
\end{tikzcd}
$$
````

Diagrams can also share a display-math block with other math, for example to
set two of them side by side. The block is then typeset as one display formula,
as LaTeX would inside `\[ ... \]`, with `amsmath` loaded for `\text`. As in
LaTeX, leave no blank lines inside the block:

````markdown
$$
\begin{tikzcd}
A \arrow[r, "f"] & B
\end{tikzcd}
\quad \text{or} \quad
\begin{tikzcd}
A \arrow[d, "f"] \\
B
\end{tikzcd}
$$
````

The concise ```` ```tikzcd ```` fenced form remains supported for existing
posts.

A `tikzpicture` environment works wherever a `tikzcd` one does: alone, among
other math, and in a list item. Math in node text is written with `$...$`, as
usual in TikZ. For a Hasse diagram, add the `hasse` style:

````markdown
$$
\begin{tikzpicture}[hasse]
  \node (xy) at (0,2) {$\{x,y\}$};
  \node (x) at (-1,1) {$\{x\}$};
  \node (y) at (1,1) {$\{y\}$};
  \node (e) at (0,0) {$\varnothing$};
  \draw (e) -- (x) -- (xy) -- (y) -- (e);
\end{tikzpicture}
$$
````

The style centres the picture on the math axis, as `tikz-cd` centres its
diagrams, so that pictures set side by side line up with each other and with
the math between them. It names the SVG "Hasse diagram", where a plain
`tikzpicture` gets "Diagram", for screen readers and the narration. It also
defines `dot`, for a diagram of points with their labels beside them:

````markdown
$$
\begin{tikzpicture}[hasse]
  \node[dot, label=right:$a$] (a) at (0,1) {};
  \node[dot, label=right:$b$] (b) at (0,0) {};
  \draw (b) -- (a);
\end{tikzpicture}
\quad \text{and} \quad
\begin{tikzpicture}[hasse]
  \node[dot, label=left:$c$] (c) at (0,0) {};
  \node[dot, label=right:$d$] (d) at (1,0) {};
  \draw (c) -- (d);
\end{tikzpicture}
$$
````

A matrix of [nicematrix](https://ctan.org/pkg/nicematrix) goes the same way, as
MathJax cannot typeset it. A display formula that holds one of the package's
matrices or arrays (`pNiceMatrix`, `bNiceArray`, `NiceArrayWithDelims`, ...) is
typeset whole by LaTeX, as diagrams among other math are:

````markdown
$$
[\tau]^{\mathrm{B}}_{\Gamma} =
\begin{pNiceMatrix}[first-row,last-col]
  \beta_{1} & \Cdots & \beta_{n} & \\
  a_{11} & \Cdots & a_{1n} & \gamma_{1} \\
  \Vdots & \Ddots & \Vdots & \Vdots \\
  a_{m1} & \Cdots & a_{mn} & \gamma_{m}
\end{pNiceMatrix}.
$$
````

Such a formula takes no `\tag`, and so no QED at its end (`\tag*{\(\square\)}`),
and one on several lines takes `aligned`, not `align`. Its document also has
`mathtools` and the site's macros, `\whitestar` and `\lowparen`, which MathJax
has, and the TikZ library that `\Hbrace` and `\Vbrace` need. LaTeX runs until
the positions nicematrix keeps in the aux file stop changing, at most four
times. nicematrix leaves no room for what `\CodeAfter` draws outside the matrix,
as `\OverBrace` does; the SVG grows to take it in. On the page its rules and
dotted lines take the colour of the text, as MathJax's do. CI installs the
package with Ubuntu's `texlive-science`, which may be older than the TeX Live
here: a feature new to nicematrix can work here and fail there.
`scripts/format_math.py` leaves the formula as it was typed.

A caption makes a diagram a figure. It is the paragraph right under the diagram,
opening with a bold label:

````markdown
The relationships are summarized in Figure 1.1.1.

$$
\begin{tikzpicture}
  \node[draw, rounded corners] (a) {$A$};
  \node[draw, rounded corners, right=5em of a] (b) {$B$};
  \draw[->] (a) -- (b);
\end{tikzpicture}
$$

**Figure 1.1.1.** A caption
````

The page sets the caption under the diagram in the text's own type, a size smaller
and with its label in bold, and scales a diagram wider than the column (on a phone) down to fit it
rather than scrolling it sideways; the book makes the figure a float, with the
caption its class sets. As in AMS style, figures are numbered apart from the
statements, each is cited in the text as `Figure 1.1.1`, which links to it, and a
caption that is not a full sentence ends without a period. A caption may be its
label alone, `**Figure 1.1.1**`. `_docs/STRUCTURE.md` has the details.

A post has no preamble of its own, so every diagram's document loads `amsmath`,
`amssymb`, and TikZ's `positioning` library. `TIKZ_PREAMBLE` in
`_plugins/tikzcd_renderer.rb` holds what is added to TikZ, and
`NICEMATRIX_PREAMBLE` what a formula with a matrix of nicematrix adds; its star
is the one `scripts/white_star.py` draws for the book. The Obsidian plugin's
`main.js` keeps a copy of both, which `_tests/test_tikzcd_renderer.rb` checks
against them. A change to either has to raise `CACHE_VERSION` in both files,
since the caches are keyed by the diagram's source alone.

Lines take the weight of `tikz-cd`'s arrows unless the picture gives them a
width of its own, as `\draw[thick]` does. `tikz-cd` draws its arrows at the
math font's rule thickness, which is that of the font's own arrows, so on the
site such a line is as heavy as the shaft of a formula's `\to`: New Computer
Modern Book's 0.048em, as in LaTeX, since neither takes a stroke of its own
(`assets/css/post.css`); the rules of a matrix of nicematrix stay thinner. Lines
and dots that TeX leaves black take the colour of the text, and a colour the
picture gives them stays, while node text keeps the colour of the page: its
characters are drawn in `currentColor`, as described below.

`_plugins/tikzcd_renderer.rb` wraps each block in a standalone LaTeX document,
compiles it with `latex`, converts the DVI output to inline SVG with `dvisvgm`,
and caches the resulting SVG under `.jekyll-cache/tikzcd`. The generated SVG
IDs are namespaced before insertion so multiple diagrams can safely appear in
one post.

A diagram's name shows no tooltip under the pointer. On the site it is the SVG's
`aria-label`; a `<title>` element would show one. Obsidian shows one for an
`aria-label` too, so its plugin refers to a `<desc>` with `aria-labelledby`.

A diagram's math is matched to the MathJax math around it:

- The LaTeX document uses the 10pt Computer Modern designs at every size and
  MathJax's script sizes (7.07pt and 5pt), where TeX would switch to the
  heavier optical sizes (`cmmi7`, `cmmi5`, ...) for labels.
- The SVG width and height are given in `ex` the way MathJax sizes its own SVG
  output, so 10pt is one MathJax em at every font size.
- Every glyph stays where TeX put it but is drawn with the outline MathJax
  draws, New Computer Modern Book's. `_plugins/tikzcd_glyphs.json` holds the
  outlines and, for the symbols whose widths are not Computer Modern's (the
  calligraphic capitals, `\circ`, ...), the metrics LaTeX sets them in.
  `scripts/diagram_glyphs.py` writes the file from the fonts in TeX Live; CI
  needs none of them. A glyph that is not in it stays Computer Modern's.
- Each glyph path carries a stroke proportional to its font size, MathJax's own:
  `--tikzcd-glyph-stroke` in `assets/css/post.css` is the `--math-blacker` that
  `assets/js/mathjax-config.js` publishes, which is none (see "Math and Post
  Styling"). A glyph of Computer Modern takes
  `--tikzcd-cm-glyph-stroke`, which makes up for its thinner outline, except a
  piece of a tall delimiter, as around a matrix, which is heavy enough.
- The pieces TeX builds a tall delimiter from (a bracket's top, the lengths of
  its bar, its bottom) are drawn as one path. Drawn apart, a length of bar, a
  plain rectangle, came out wider in Safari on an iPad than the pieces around
  it, its sides rounded out to whole pixels, so that the middle of a bracket
  looked darker than its ends; other browsers left a faint seam where two
  pieces met.

The text of a `tikzpicture`, what its nodes hold outside `$...$`, is matched to
the page's text instead. It is text in the SVG too, set by the browser in the
page's font, each character where TeX put it. TeX sets it 1.0255 times as large
as the math, which is how much larger the page's text is than MathJax's math, so
`\normalsize` in a picture is the size of the text around it.

For Obsidian preview, enable the tracked `Math Preview` plugin and install a
TeX distribution that provides `latex`, `dvisvgm`, `tikz-cd`, and `nicematrix`.
The plugin runs before the normal Markdown post-processors, diverts display math
holding `tikzcd` or `tikzpicture` environments or a matrix of nicematrix to the
same TeX-to-SVG pipeline used by the site, and leaves all other display math for
MathJax. Its SVG output is scaled to match the surrounding MathJax typography.

This site contains many Markdown posts with inline LaTeX math written as
`$...$`. Plain GitHub Pages/Jekyll rendering can confuse characters inside
math, especially `_` and `*`, with Markdown emphasis syntax. Typical symptoms
are:

- Inline math such as `$<_A$` opening an unintended `<em>` tag.
- Text such as `*lexicographic order relation*` appearing literally instead of
  italicized.
- Ordinary emphasis near math being broken by underscores inside math.

To avoid this, `_plugins/inline_math_preprocessor.rb` protects inline math
before Markdown rendering and restores it afterward as:

```html
<span class="math-inline">\( ... \)</span>
```

This means these math/emphasis issues should be fixed at the build layer, not by
rewriting each post.

When punctuation immediately follows inline math, the preprocessor moves that
punctuation into the same wrapper and adds `math-inline-punctuated`. The paired
CSS rule prevents a line break from leaving the punctuation on a line by itself.
It applies once MathJax has set the formula; until then the span contains the
TeX source, which wraps as its paragraph does (see the iPad note under Math and
Post Styling).

## Repository Structure Notes

The repo intentionally uses a few Jekyll-specific files that may look
removable at first glance. Keep these notes in mind before simplifying the
structure.

### Posts and Categories

- `_posts` is the content source. Nested folders are meaningful, not just
  organization.
- Each post has `category_path` in its front matter. This mirrors the folder
  path under `_posts` and is used for the home page category tree, post header
  category label, and theorem/definition reference scope.
- Numbered and roman-numeral folder prefixes such as `I. Calculus` and
  `1. Vector Spaces` are used for ordering. The UI hides many of these prefixes
  when displaying titles/categories, so do not remove them only because they are
  not visible on the site.
- `_site` is generated output. Do not edit `_site` directly; changes should be
  made in `_posts`, layouts, includes, assets, or plugins.

### Front Matter

- `scripts/sync_posts_front_matter.py` manages the standard front matter keys:
  `layout`, `title`, `date`, `category_path`, `created_at`, and
  `last_modified_at`.
- Running the sync script may rewrite those managed keys based on filename,
  folder path, and file timestamps. Put custom front matter in other keys if it
  should be preserved.
- It also writes every post's keys in one order, so Obsidian's properties panel
  lists them alike: `layout`, `category_path`, `title`, `permalink`, `date`,
  `created_at`, `last_modified_at`, `narration`, `published`, `description`.
  Other keys (`source_note`, `line_indent`) follow in the order they were written.
- `narration` and `published` are checkboxes in Obsidian's properties panel,
  unticked in a new post, and the sync script adds them unticked to a post
  without them. `narration` asks for audio (`_narrator/README.md`). `published`
  is Jekyll's own key: an unticked post stays off the site, with no page and no
  place in the lists, the sitemap, or the feed, while Preview builds it anyway,
  so it can be read as it will look. Unticking a post that is online takes it
  down on the next Publish; its URL is left to return 404, with no redirect.
- `title` is the exception: an existing title is kept as written, so it may
  differ from the filename. The script derives it from the filename only when
  the key is missing, so renaming a post does not change its title; delete the
  `title` line to regenerate it.
- `permalink` is written only by Publish (`--freeze-permalinks`): a post's URL
  is frozen when it first goes out, that is, on the first Publish with
  `published` ticked, so a draft's title can change freely until then. From
  then on the URL follows the title: when the title, or the textbook the post
  is filed under, no longer gives the URL in `permalink`, Publish writes the
  URL of the current title over it and carries over what hung on the old one
  (see Post URLs below). Renumbering a post, renaming its file, or moving it
  within its textbook keeps its URL. A permalink edited by hand gives way to
  the title's URL on the next Publish.
- New posts should keep the filename pattern `YYYY-MM-DD-title.md`. Files
  without a date prefix may be renamed by the sync script.
- The Obsidian templates in `templates/` help create/update post front matter,
  but the Python sync script is the more consistent source of truth when many
  files need repair.

### Post URLs

- A post is served at `/<subject>/<title>/`, both without ordering numbers:
  `/linear-algebra/vector-spaces/`. The subject is the textbook (the folder above
  the section), or for a post filed directly under a second-level category, that
  category; under `Others` the level above stands in and the section is added
  (`/mathematics/questions/linear-algebra/`). Two posts that would share a URL
  both add their section's name (`/introduction-to-analysis/exercises-metric-spaces/`);
  a post whose title an older post of its textbook has adds its own, and the
  older post keeps its URL.
  `_plugins/permalinks.rb` derives it for a post without `permalink:`, and
  `scripts/sync_posts_front_matter.py` freezes the same URL on Publish; the two
  derivations must agree (`_tests/test_permalinks.rb` and
  `_tests/test_sync_front_matter.py` check the same cases).
- `_data/redirects.yml` maps old URLs to the pages that replaced them, among them
  the date-and-file-name URLs (`/2026/10/08/6.-Bases-and-Dimension.html`) every
  post had before 2026-10-22. Each old URL gets a small page with an instant meta
  refresh, a canonical link and `noindex`; Google treats such a refresh as a
  permanent redirect. They stay out of the sitemap, and a target that is no page
  of the site is a build warning.
- When a post's URL changes (its title or textbook no longer gives it, or its
  `permalink:` is deleted), Publish runs
  `scripts/move_post_urls.py --apply` right after the freeze. The old URL goes
  into `_data/redirects.yml`, and a redirect that led to it now leads to the
  new URL, so none takes two steps. The post's narration moves from
  `_narration/<old url path>/` to the new path, and its podcast episode keeps
  its guid in `_narration/podcast-guids.json` (`_narrator/README.md`, Moving a
  page). The URL a post had is the one in HEAD; a post that was moved or
  renamed is found there by its `created_at`. A post with `published: false`,
  in HEAD or now, is off the site, so nothing is carried over for it.
- Preview says how many URLs the next Publish will move (the list is in
  `site.log`) and serves a retitled post at its old URL until then.
  `python3 scripts/move_post_urls.py` lists what Publish would move.

### Home Page Category Tree

- `index.md` discovers top-level categories from `site.posts`. It keeps posts
  whose `category_path` has only one item directly on the home page and links
  each second-level category to its own generated index page.
- The penultimate folder in a post's `category_path` represents its textbook;
  the final folder represents a section within that textbook. Only the section
  folder shows its ordering prefix in category entries and breadcrumbs; every
  other level (top-level, intermediate folders, and the textbook itself) hides
  it. Sections are detected as the one level without a generated index page.
- `_plugins/subcategory_pages_generator.rb` creates an index page for every
  distinct `category_path` prefix below the top level through the textbook. For
  example, a post at `Mathematics / Algebra / Linear Algebra / Vector Spaces`
  produces pages for `Algebra` and `Linear Algebra`, but not `Vector Spaces`.
  Generated URLs mirror that hierarchy under `/categories/`; ordering prefixes
  are omitted from URL slugs so reordering categories does not break links.
- `_layouts/subcategory.html` normally renders direct posts and the immediately
  nested categories for the selected path. When the selected path is the
  textbook, it also expands each final folder's posts as a hierarchical contents
  list. Final folders are headings rather than links because they do not have
  separate index pages. The textbook is detected from the path rather than from
  a fixed depth. Textbook pages receive their own contents-layout class; other
  generated indexes use the same category-tree styling as the home page.
- `_includes/category_tree.html` recursively groups posts by `category_path`.
  It also hides numeric and roman-numeral ordering prefixes in visible category
  and post labels while preserving those prefixes in the real folder/title data
  for ordering.
- `assets/js/edited-time.js` runs on the home page and generated category index
  pages, turning `last_modified_at` into relative edited-time labels.

### Post Layout

- `_layouts/post.html` builds a visible post number from the final section
  folder and the post title. A textbook's own ordering prefix is not included.
- The post header shows the second item of `category_path` above the title and
  strips ordering prefixes there. For example, `III. Topology` displays as
  `Topology` and links to that subcategory's generated index page.
- The layout sets `data-reference-scope` from the penultimate, textbook folder.
  This keeps theorem/definition links scoped to their textbook even when more
  category layers are inserted before it. Its ordering prefix is stripped so
  reordering textbooks does not change the reference scope.
- Post dates use `"%B %-d, %Y"` so dates render as `June 2, 2026`, not
  `June 02, 2026`.

### Search Metadata

`_plugins/search_metadata.rb` gives jekyll-seo-tag better input; nothing in it
changes the `<h1>` or the post body.

- Titles: a post's `<title>` is its title without the number, then its textbook
  (the folder above its section): `Axioms and Examples — Group Theory`. A post
  filed directly under a second-level category takes that category; `Others`
  names nothing, so the level above it stands in. When two pages would share a
  title, the section takes the textbook's place (`Exercises — Metric Spaces`). A
  category index is titled by its category and the top-level category above it
  (`Linear Algebra — Mathematics`). The plugin stores the result as `seo_title`
  and teaches the seo tag to prefer it to `title`, which stays the `<h1>`. A
  title still shared after this is a build warning. No `<title>` carries the
  site name (`title` in `_config.yml`), which jekyll-seo-tag would append; it is
  given as `og:site_name`. The home page is titled `Home` (`index.md`).
- Descriptions: write `description:` in a post's front matter, as plain text
  without TeX (it is what search results show under the title). A post without
  one gets its first whole sentences of prose, its inline math written out as
  Unicode text by `_plugins/tex_text.rb` (`$X\times Y$` → `X × Y`); a sentence
  whose math has no faithful text form, that starts with a formula, or that only
  sets up notation (`Let …`) is skipped. A category index lists its posts, or
  its subcategories.
- `_includes/breadcrumbs.html` also writes the trail as a schema.org
  `BreadcrumbList`, keeping only the crumbs that have a page. It comes after the
  seo tag's own JSON-LD in `<head>`, which `_narrator/skeleton.py` reads first for
  `dateModified`; keep that order.

### Markdown Sources

`_plugins/markdown_sources.rb` serves each built post's Markdown beside its page:
`/linear-algebra/lattices/` has `/linear-algebra/lattices.md`, which the page's
`<head>` names with `<link rel="alternate" type="text/markdown">`.

- The text after the front matter is the post's file, byte for byte, so math stays
  TeX and diagrams stay TikZ. It is read from disk, not from `post.content`, which
  other plugins rewrite.
- The front matter opens with `canonical_url` and `author`, then keeps `title`,
  `description`, `date`, `last_modified_at` and `source_note` as the post writes
  them. Nothing else goes out, so a new key stays private until it is added to
  `KEPT_KEYS`. `source_note` has to stay: it credits the books a post draws on.
- A source is a static file: as a page, a `.md` would come out of kramdown as HTML.
- GitHub Pages cannot send `noindex` or canonical headers for these files, so
  `pages/robots.txt` keeps Googlebot off `*.md`, and other crawlers may read them.
  The sitemap lists only the HTML pages. A source moves with its post, and
  `_data/redirects.yml` covers the page only.

### Macros

`_posts/Macros.md`, a note of the vault, defines short commands for the posts'
formulas as `\newcommand` lines in `latex` code blocks: `\aut` for
`\operatorname{Aut}`, `\R` for `\mathbb{R}`, `\seq` for `\subseteq`. A macro
takes no arguments, and one may use another.

- Obsidian writes them out in a note as the note comes into Reading view,
  before the view shows it: the Math Preview plugin rewrites the note's
  formulas, `$\aut(G)$` becoming `$\operatorname{Aut}(G)$`. A note switched
  there from Source mode is rewritten in the editor, so what was typed and not
  yet saved is included and one undo takes it back; a note opened there is
  rewritten as it is read, and saved.
- Preview and Publish write out whatever is left, in the formulas step
  (`scripts/format_math.py`, with `scripts/tex_macros.py`), before the layout.
  So the site, the book and the narration only see standard TeX, and nothing
  there reads the note.
- `_tests/test_format_math.py` holds the plugin to the scripts, on
  `_tests/tex_macros_cases.json` and every post: it finds the same formulas and
  writes them out alike, and Publish lays a note out the same either way.
- `\end{…}`, `\tag{…}` and `\tag*{…}` keep their LaTeX meaning, and a bare `\end`
  or `\tag` is the macro. Any other name is written out wherever it stands in a
  formula, so a name the posts already use in another sense changes those
  formulas, and their sections are narrated again. For that reason `\phi`, which
  96 formulas use for ϕ, is no macro.
- The note is no post. `NOT_POSTS` in `scripts/sync_posts_front_matter.py` keeps
  Preview from dating it, and keeps the scripts that read posts away from it.

### Standalone Pages

- `pages/` holds the pages the footer links to (About, Contact, License); each
  sets its URL with `permalink`. `robots.txt` lives here too rather than at the
  root, where Site - Publish would stop on a new top-level path; having one
  replaces the file jekyll-sitemap would write, so it keeps the `Sitemap:` line.
  The pages use `_layouts/page.html`, which repeats
  the post title, rule, and body markup so `post.css` sets them like posts,
  without the post scripts. Without `main.js` an ordered list gets no labels,
  so these pages use bulleted lists only. Their `<article>` is `class="page"`,
  not `post`: `_narrator` takes every `<article class="post">` for a post.
- The footer's copyright years come from `_includes/copyright_years.html`: the
  year of the oldest post, then a range up to the build year once they differ.
  The License page uses the same include.

### Reference Links

- `assets/js/main.js` is a Jekyll-processed JavaScript file. The leading front
  matter markers are intentional because it embeds the compact reference index
  generated by `_plugins/reference_label_targets.rb`.
- The build scans posts for labels such as `Definition 1.3.9` and
  `Exercise 1.3.9`, and the browser links fully qualified references to the
  matching label in the same `data-reference-scope`. A bare number such as
  `1.3.9` is linked only when it identifies exactly one target in that scope.
- Each numbered post is also a target, as the section its title shows:
  `Section 4.3` links to the post `3. …` in the chapter folder `4. …` of the
  same textbook (`hierarchical_post_number` in `_plugins/category_labels.rb`,
  which numbers the title too). Like a figure, a section is linked only after
  its kind, never as a bare `4.3`, which may be a decimal, so `Sections 4.2
  and 4.3` stays text. The book links it the same way (`scripts/book`).
- If theorem/definition links disappear, check the `textbook_category` filter,
  `_plugins/reference_label_targets.rb`, `_layouts/post.html`, and the embedded
  `referenceTargetsByScope` in `assets/js/main.js` still agree.

### Math and Post Styling

- `assets/css/style.scss` self-hosts New Computer Modern 10 Book for the
  site's roman and italic text, with the matching bold faces. The font files
  and their GUST Font License are kept under
  `assets/fonts/new-computer-modern`.
- MathJax uses its `mathjax-newcm` output font so formulas match the site's
  New Computer Modern text without changing the existing SVG renderer.
- Text and math are drawn from their outlines alone, as LaTeX's are, and so
  weigh the same. macOS font smoothing would thicken the text and never
  MathJax's SVG paths, so `style.scss` turns it off, and MathJax adds no stroke
  to its glyphs (`blacker` and `--math-blacker` in
  `assets/js/mathjax-config.js` are 0). The running text is black
  (`--body-text-color` in `assets/css/post.css`): the text of a LaTeX PDF in
  the same font (`scripts/book/external-book.cls`) has the same stems, while a
  PDF viewer on a Mac thickens it as font smoothing would. On an iPhone or an
  iPad (`pointer: coarse`) it is `#1f1f1f` instead, `#e0e0e0` in dark mode; a
  narrow window on a Mac stays black.
- MathJax stretches a tall delimiter with a length of bar between its ends,
  and where the font's bar is a lone rectangle (a bracket's, a parenthesis's,
  a brace's, an arrow's) it is drawn as two halves that meet across it
  (`splitRectangularBars` in `assets/js/mathjax-config.js`). Safari on an iPad
  drew a lone rectangle wider than it is, its sides rounded out to whole
  pixels, so that the middle of a tall bracket looked darker than its ends. A
  diagram's delimiters are drawn as one path for the same reason.
- A tap or a click on a formula does nothing. MathJax 4's expression explorer,
  which would box the part tapped in blue and make every formula a stop for the
  Tab key, is off, with the enrichment behind it and behind MathJax's speech
  (`menuOptions` in `assets/js/mathjax-config.js`; with the menu component
  loaded, `enableExplorer` alone changes nothing). A screen reader reads the
  MathML that MathJax hides in each formula instead, as under MathJax 3.
- On an iPhone or an iPad, where the system draws a selection, its lines join
  into one block, as in text without formulas, and a line with a formula is
  highlighted no lower than its text. WebKit starts the highlight afresh after
  anything out of the flow, so `assets/css/post.css` keeps the MathML that
  MathJax hides in each formula, absolutely positioned by MathJax, in the line:
  a box of 1px, its margin giving the 1px back, from which the MathML hangs
  over its formula, where a screen reader outlines it. MathJax's breakpoints,
  spaces in a font that reaches 0.75em below the baseline, are raised into the
  text's height.
- Safari on an iPad shows a site as on a desktop, and when a page is more than
  20px wider than the screen as its document is parsed, or as it finishes
  loading, it lays the page out wider, up to 1280px, and zooms out to fit, until
  the page is reloaded (`shrinkToFitContent` in WebKit's `WebPageIOS.mm`).
  Before MathJax sets a post's formulas, the page has their TeX source in their
  place, and where an inline formula is kept on one line with its punctuation,
  that source can be wider than a tablet's column (740px for one in *Matrix
  Multiplication*). So on a first visit, when MathJax finished after the page
  had loaded, a post opened zoomed out. The source now wraps until MathJax has
  set it (`assets/css/post.css`), and the viewport `<meta>` in
  `_layouts/default.html` carries `shrink-to-fit=no`, WebKit's opt-out: no page
  is scaled to fit, and what is wider than the column scrolls sideways.
- A formula in a line breaks where TeX breaks one (The TeXbook, chapter 18):
  after a relation or a binary operator on its outer level, which ends the
  line, with the space after it dropped. It does not break after its last
  item, before a relation, inside braces or `\left…\right`, at a space such as
  `\quad` or `\,`, or after a `-` or `\ast` with nothing on its left to
  operate on, which TeX counts as an ordinary symbol: `$(\ast)$` stays whole.
  An author's `\allowbreak`, `\nobreak`, `\goodbreak` and `\break` are kept,
  and `\whitestar`, `\mathbin{…}` and `\mathrel{…}` break as operators do.
  MathJax's own breaks, before every operator it read as binary or relational
  and at every space, are replaced in `assets/js/mathjax-config.js`, which also
  keeps the space after an operator that a line may end with, a space MathJax
  lost. Unlike TeX's, the arrow of `\implies` and `\iff` does not break:
  MathJax cannot drop the `\;` after it at a break.
- `assets/js/mathjax-config.js` prepares math before MathJax runs. It handles
  raw `$...$` fallback normalization, list items containing display math,
  ordered-list marker prefixes, mobile math scrolling, and MathJax startup
  visibility. It also defines `\lowparen{...}` for a lowered, fixed-size pair
  of parentheses around large operators with lower limits.
- `_posts/.obsidian/plugins/math-preview/main.js` registers the same
  `\lowparen{...}` definition with Obsidian's MathJax instance when the vault
  plugin loads.
- `\whitestar` is ☆ (U+2606) at 55%, raised and stroked, set in the site's own
  one-glyph face, White Star (`assets/fonts/white-star`, declared in
  `style.scss`), so that every reader sees the same star; before it, the star
  came from the reader's fonts (Songti SC in Safari on a Mac). MathJax measures
  the star as it sets it, so `mathjax-config.js` loads the face first.
  `python3 scripts/white_star.py` draws the face and, from the same numbers, the
  book's star (`scripts/book/site-macros.tex`); `--check`, which
  `_tests/test_white_star.py` runs, fails when either is stale. Obsidian's
  preview keeps its own `\whitestar` and the system's star.
- Statement names written immediately after a numbered label, such as
  `**Theorem 1.1.1.** (Example name).`, are kept upright even when theorem
  text is italicized.
- Words in a formula take the shape of the sentence around it, as amsmath's
  `\text` does: in italic theorem text, `\text{...}`, `\mbox{...}`, and
  `\textrm{...}` come out italic, while `\textup{...}`, `\textnormal{...}`,
  operator names, and equation tags stay upright. MathJax would draw them
  upright, so `assets/js/mathjax-config.js` gives them TeX's text italic
  (`-tex-mathit`).
- Post prose is converted into semantic units after MathJax finishes. A source
  soft newline starts a new `<p>` with a `1em` first-line indent; the first
  paragraph after the post title or a Markdown heading is not indented. The
  same soft-newline rule applies inside a labeled environment: its opening
  paragraph is flush left and each soft-line continuation is indented `1em`.
- In ordinary prose, one blank line after display math or a list continues the
  preceding paragraph, so the following line is not indented. Two blank lines
  start a new paragraph with a `1em` first-line indent. This matches the
  continuation rule inside labeled environments.
- Posts with `line_indent: false` still convert every source soft newline into
  a separate paragraph, but suppress the first-line indent. Soft-line
  continuations remain adjacent, while source paragraphs separated by a blank
  line retain one line of vertical space.
- A paragraph beginning with a supported bold label (`Definition`, `Theorem`,
  `Lemma`, `Corollary`, `Proposition`, `Remark`, `Example`, `Principle`,
  `Notation`, `Axiom`, or `Exercise`) or an italic proof marker (`Proof`,
  `Subproof`, or `Solution`) starts a labeled `<section>` environment. Display
  math, tables, lists, diagrams, and code blocks adjacent to the statement stay
  inside that environment. Theorem-like environments inherit the existing
  italic statement style.
- `Proof` environments end only at their `\square` QED marker, while `Subproof`
  environments end only at their `\blacksquare` marker; blank lines and nested
  labels do not close either environment. Inline markers use the existing
  `<span class="qed">...</span>` form, and a display-math ending is detected from
  `\tag*{...}`. A `Subproof` encountered before the enclosing proof's QED marker
  becomes a nested `<section>` inside that proof. If a matching QED marker is
  missing, the proof-like block is left ungrouped instead of consuming the
  remainder of the post.
- An inline QED marker is set as amsthm's `\qed` sets it: flush right on the
  proof's last line, at least `1em` after the last word, and, when the two do
  not fit, taken to the next line together with that word rather than alone
  (`assets/css/post.css`). The build drops a space before the span, as `\qed`'s
  `\unskip` does (`_plugins/post_entry_breaks.rb`), so a space there or none
  sets the same.
- The QED symbol is amsthm's `\openbox`: a square of 0.4pt rules, about as tall
  as a capital, on the baseline; a subproof's is the same box filled. Posts keep
  writing `\square` and `\blacksquare`, in the QED span or in the `\tag*{…}` of
  a display that ends a proof, and `assets/js/mathjax-config.js` swaps them as
  MathJax reads them. It draws the box's rules after MathJax typesets it, and
  keeps the original symbol, hidden, so that a screen reader still names it.
  The rules take the stroke the site gives math glyphs (`--math-blacker`,
  none), so that they weigh against the math and the text as `\openbox`'s do
  in LaTeX.
- Justified text is broken into lines as TeX breaks a paragraph
  (`assets/js/line-breaking.js`), not a line at a time as the browser does,
  which leaves wide spaces on a line that a formula or a long word just fails
  to join. The Knuth–Plass algorithm, with plain TeX's parameters, chooses the
  breaks of each paragraph and list item together, letting a line's spaces
  stretch by half their width or shrink to 0.222em, the narrowest TeX sets
  Computer Modern's interword space, and hyphenating with TeX's
  American English patterns (`assets/js/hyphenation-en-us.js`, from TeX Live's
  hyph-utf8). A formula breaks only where TeX breaks one, after a relation or
  a binary operator, and a statement's label only when it is wider than the
  column. When no way of breaking keeps every line within TeX's tolerance, the
  most evenly spaced one is still justified, however loose; a statement's label
  is set alone on its line only as a last resort, to spare a line spaces some
  four and a half times their width. A run-in heading (`**T.**`, `**3. T.**`)
  is no label: as LaTeX sets the title of a run-in `\paragraph` or
  `\subsection`, and the book its run-in heads, it is text of the paragraph.
  Its spaces stretch and shrink with the line's, its words hyphenate, and a
  line may end inside it or right after it, where a numbered heading's gap is
  dropped as TeX drops glue at a break. A heading too wide to share its line
  with the next word is then never left with the rest of the line empty after
  it. The breaks are worked out again when the
  column changes width; printing, and a browser without
  `text-wrap-mode`, leave the lines to the browser. The styles that set the
  chosen lines are in `post.css`.
- A normal blank line ends a labeled environment when the following block is
  prose. Because Markdown requires blank lines around display math and other
  block structures, one blank line after such a block keeps the following
  paragraph in the environment without indentation. Two blank lines keep it in
  the environment with a `1em` first-line indent. To force a boundary between a
  terminal structural block and unlabelled prose, leave three blank lines;
  `_plugins/post_entry_breaks.rb` preserves these distinctions as hidden semantic
  markers.
- English posts mark usage labels and examples with `.english-annotation`
  during rendering (`_plugins/english_annotations.rb`). An example is an italic
  span that follows a colon and runs to the end of the line
  (`…: *example.*`), on any line; a usage label is `*[…]*`, `*Computing*`, or
  `*Linguistics*` directly after a bold headword's colon. This keeps those
  annotations muted without changing pronunciations, lexical categories, or
  ordinary emphasis.
- For bibliography-style lists under `## References`, use an ordered list and
  put `{:reference}` directly below it. The preprocessor maps that tag to
  `class="reference"`, and ordered-list markers render as `[1]` instead of
  `(1)`. The section is set after the footnotes
  (`_plugins/document_structure.rb`), at their size and under the same rule
  (`post.css`).
- To credit a source in prose instead, set `source_note:` in the front matter:
  `source_note: The presentation in this section draws in part on Friedberg,
  Insel, and Spence, *Linear Algebra*, 5th ed. (2025).` It is Markdown, set at
  the head of the site footer past a rule, above a sentence on when the page was
  first published and last updated (`_includes/post-colophon.html`). It is not
  part of the text, so neither the narration nor the feed carries it. Quote the
  value if it starts with `*` or contains `: `, which YAML reads otherwise.
- Dates shown to readers (a post's colophon, the category lists) are the day in
  Korea, as the front matter writes them, though the site builds in UTC:
  `{{ page.date | kst_date }}` (`_plugins/kst_date.rb`).
- `assets/css/post.css` is paired with `mathjax-config.js`. It styles custom
  ordered-list markers, display math scrolling, reference-link boxes, QED
  markers, and hides the post body while MathJax is loading.
- `assets/css/style.scss` contains the local reset and global site styles. The
  front matter at the top is intentional so Jekyll processes the Sass file.
- To prevent line breaks in selected table columns, put an inline attribute list
  directly below the table, such as `{:nowrap-columns="1,3"}`. Column numbers are
  one-based; commas and spaces can both separate multiple columns.
- `assets/css/index.css` is only for the home page category tree and edited
  time labels.
- Dark mode follows the device setting. Black and white swap while every
  colour keeps its hue and saturation (pure red stays red; images are left
  alone; the few colours adjusted for the black page are in `ADJUSTED` in the
  script). The `@media (prefers-color-scheme: dark)` block at the end of
  `style.scss`, `post.css`, and `index.css` is generated by
  `python3 scripts/dark_mode_css.py`, which Preview and Publish run before
  they build, so a colour changed in those files takes its dark twin by
  itself; run it by hand to see the result in `jekyll serve`. The script
  inverts a colour only in a property whose name contains `color`,
  `background`, `border`, `outline` or `shadow` (or is `fill` or `stroke`),
  so a custom property that holds a colour needs such a name: `--hr-color`
  is inverted, while a colour written straight into `--hr-style` would stay
  light in dark mode. `python3 scripts/dark_mode_css.py --check` changes
  nothing and fails when a block no longer matches its stylesheet;
  `_tests/test_dark_mode_css.py` runs it.

### Other Includes

- `_includes/breadcrumbs.html` renders `Home` followed by the levels of the
  page's `category_path` that have a generated index page, as links, and a
  textbook's final section folder, unlinked. The top-level category has no index
  page (the home page lists it) and gets no crumb, so a post at `Mathematics /
  Linear Algebra / Preliminaries` shows `Home › Linear Algebra › 1 Preliminaries`.
  The trail always stays on one line at every width:
  when it is wider than the column, `.breadcrumb-list` in `style.scss` scrolls
  sideways instead of wrapping, so every crumb stays reachable. A page with
  `layout: page` has no `category_path`; its title follows `Home` as the
  current crumb.
- `_includes/scroll-fade.html` defines `watchScrollFade` for every sideways
  scroller: the breadcrumb and code blocks (watched from the page's markup),
  tables (`main.js`, which wraps them), and display math and commutative
  diagrams wider than the column (`mathjax-config.js`). Such a scroller keeps
  the browser's own scrollbar (on phones and a Mac with a trackpad, shown only
  while scrolling), and a side with content scrolled out of view fades out as
  well (`.scroll-fade` in `style.scss`). A scrollbar that takes room of its own
  below the content, as on Windows, stays clear of the fade. One drawn over the
  content instead, as on a phone, would cover the last line, so such a scroller
  gets a strip of padding below its content for the bar and gives back as much of
  its bottom margin, next to the rule that sets it (`style.scss`, `post.css`):
  the strip comes out of space already there, and the page does not move. Where
  a larger margin next to the scroller makes that space (the next unit's, after
  an equation that ends a unit), `watchScrollFade` measures it and sets the
  margin that gives the strip back.
- `_includes/comments.html` contains the Giscus comment embed used by
  `_layouts/post.html`.
- `_includes/head.html` is not currently included by the active layout. Check
  before relying on it for live page behavior.

## GitHub Pages Deployment

GitHub Pages' default "Deploy from a branch" build does not run custom Jekyll
plugins from `_plugins`. If the live site is built that way, inline math may
remain as raw `$...$`, and Markdown emphasis can break again.

Pull requests targeting `main` run `.github/workflows/pr-build.yml`. This
workflow performs the complete Jekyll build with read-only repository
permissions and does not upload or deploy a Pages artifact.

Use the GitHub Actions workflow in `.github/workflows/pages.yml` instead. It
runs:

```sh
bundle exec jekyll build
```

and therefore includes the custom inline math preprocessor.

Important Pages setting:

- Repository Settings -> Pages -> Source should be set to `GitHub Actions`.

After pushing to `main`, the workflow should build and deploy the site.

## Local Build

On this machine, use Homebrew Ruby's Bundler:

```sh
/opt/homebrew/opt/ruby/bin/bundle exec jekyll build
```

For local preview:

```sh
/opt/homebrew/opt/ruby/bin/bundle exec jekyll serve
```

## Local Workflows

Two Quick Actions in `~/Library/Services` run `scripts/site.zsh`; the same commands work
from a terminal (`zsh scripts/site.zsh preview`).

- **Site - Preview** (`preview`): catch up with `origin/main` (CI's narration commits),
  sync the post front matter, lay out the TeX of the formulas, check the spelling of the
  posts, regenerate the dark-mode CSS, rebuild, and restart `jekyll serve` on :4000, with
  the posts that are not `published` yet among the others. It reports build warnings and
  what CI would change in the audio. It never commits and never spends anything.
- **Site - Publish** (`publish`): catch up, sync the front matter, lay out the TeX of the
  formulas, check the spelling, regenerate the dark-mode CSS, validate (a build into `~/Library/Caches/External-Jekyll/publish-site` and every test),
  stage everything, commit with a message summarised from the staged files
  (`scripts/commit_summary.py`), and push. The local server is left alone. A background
  `follow` then waits for the CI run, reports the deploy, and pulls the narration commit CI
  makes back.

The TeX of the posts' formulas is laid out in one form that typesets the same
(`scripts/format_math.py`): `$a^n+b_1$` becomes `$a^{n} + b_{1}$`, and `$\mathcal P(X)$`
`$\mathcal{P}(X)$`.

- Scripts and the arguments of commands stand in braces. Spaces go where TeX sets space:
  around an operation or a relation, after a comma, after `\sum` or `\sup`. A script of a few
  symbols stays one word: `x_{n+1}`, `\sum_{k=1}^{n}`, but `\sum_{i \in I}`.
- Braces that do nothing go: a pair around another, as in `\overset{{\mathrm{op}}}{\circ}`,
  which is what `\overset{\op}{\circ}` becomes when the macro is written out, and one around a
  single symbol, as in `\inf {S}` or `{F}_{n}`. Braces that change a space or a line break stay,
  as in `a{=}b`, `A/{\sim}` or `\sup {\{x\}}`.
- A display on several lines has its `$$` on lines of their own, each row of an environment on
  a line, and what the environment holds indented. The columns of a matrix or of `cases` line
  up; a matrix typed on one line stays on it.
- A space between two factors and a line break that reads well are the author's and stay. An
  operator alone on its line, or at the end of one, goes to the line after it.

A formula changes only when its tokens stay the same to TeX and to the narration, whose hashes
leave the layout out (`_narrator/README.md`), so a new layout never costs a recording. The hashes
do see most braces, but Publish takes the idle ones out before a post is recorded. A formula the
script cannot read (an unbalanced brace, a comment, an unknown environment) stays as typed and
is named in `site.log`; so does a whole post in which a `$$` is not closed. Diagrams are left
alone, and `last_modified_at` does not move. `python3 scripts/format_math.py --diff` shows what
would change; a post's path after it narrows it to that post.

The spelling check (`scripts/check_spelling.py`) asks the macOS spelling dictionary, in US
and British English, about every word of each post: its file name, title and text. Only
prose is read: math (with what is attached to it, as in `$n$th` or `$n$-ary`), code, HTML,
Liquid, link targets, numbers, non-Latin words and pronunciations (between slashes, `/mi/`,
or written in IPA) are skipped. Each word is reported once per post: Preview shows it in a
notification at once, and Publish stops on it, since the text is read aloud by the
narration and a title becomes the URL. Either way a page opens with what is new
(`~/Library/Caches/External-Jekyll/spelling.html`): by post, each word with the checker's
guesses, where it occurs and the line it is in, and a link that opens the post in Obsidian.
Leave the word as it is and the next run passes; fix it and the post drops out of the record
(`~/Library/Caches/External-Jekyll/spelling.json`; delete it to hear everything again). A
renamed file counts as a new post. A term that should pass everywhere can go into the macOS
user dictionary (Learn Spelling in any app); for many at once, add them to
`scripts/spelling_words.txt` (the names and mathematical terms macOS lacks) and run
`python3 scripts/learn_spelling.py` (`--dry-run` to see what it would learn, `--forget` to
take the list back out). `python3 scripts/check_spelling.py` lists every word the
dictionary lacks, recording nothing.

Publish stops before committing when a staged file looks like a secret, is over 5 MB, is a
new top-level path, or still has conflict markers; it unstages everything and lists them in
the log. It also stops when uncommitted edits clash with what it pulled: git leaves such a
file unmerged (and a copy in the stash), and it must be resolved by hand.

Every step and its duration goes to `~/Library/Logs/External-Jekyll/site.log`; the local
server's output to `server.log`. Narration is generated by CI only (`_narrator/README.md`).

`python3 scripts/book/build_book.py` typesets a textbook (Linear Algebra unless another is
named) as a LaTeX book, PDF and all, from the built pages, under
`~/Library/Caches/External-Jekyll/book/`. It reads the structure of `_docs/STRUCTURE.md`, as
the narration does; `scripts/book/README.md` has the rest.

## License

The articles in `_posts`, with their figures and audio narration, are licensed
under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/);
the License page (`pages/license.md`, served at `/license/`) gives the terms
readers see. The code that builds the site is under the MIT License
(`LICENSE`). Third-party files keep their own licenses: the fonts in
`assets/fonts/new-computer-modern` (GUST Font License) and
`assets/fonts/stix-two` (SIL Open Font License), each with its license file.
