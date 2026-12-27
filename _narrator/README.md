# `_narrator` — narration for this site

Build-time pipeline: built post HTML → **skeleton** → script → audio → manifest + podcast
feed. Each stage's output is content-addressed by the previous stage's hash, so an edit
regenerates only what it touched. Stdlib Python only; run from the repository root.
The directory starts with `_` so Jekyll never publishes it.

| stage | status | input → output |
|---|---|---|
| 1 skeleton | **done** | `_site/**/*.html` → sectioned prose+math stream, hashed per section |
| 2 script | **done** | skeleton section + document glossary → lecture script (LLM), editable in `_narration/` |
| 3 voice | **done** | script → TTS → mastered mp3 with exact section offsets + ID3 chapters |
| 4 publish | **done** | mp3 → R2 (+ section-cache mirror), `_site/audio/<url>.json` per page, `podcast.xml`, in-page player |

## Stage 1 — skeleton

```bash
python3 -m _narrator skeleton _site/2026/07/31/2.-Compact-Sets.html     # readable stream
python3 -m _narrator skeleton https://yeonsolkim.com/2026/07/30/2.-Compact-Sets.html --json out.json
python3 -m _narrator skeleton _site                                      # one line per post
python3 -m unittest _narrator.tests.test_skeleton                        # 16 checks incl. a golden hash
```

**Input is the built HTML, not the Markdown** — what is narrated is exactly what is
published (Liquid resolved, plugin markup present). Local builds and the Actions build
produce byte-identical post bodies (verified), so hashes agree across machines.

**Stream format** (per section; the old extension's `extract.js` format, so the existing
spoken-math prompt applies unchanged):

```
Theorem 2.2.3. Let [MATH 1; TeX] M [/MATH] be a metric space and let [MATH 2; TeX] A\subseteq N\subseteq M [/MATH]. …

[MATH 17; TeX display] A\subseteq \bigcup_{k=1}^{n}V_{i_k}\tag{$\ast$} [/MATH]

Proof. … Therefore [MATH 43; TeX] A [/MATH] is compact in [MATH 44; TeX] M [/MATH]. [END PROOF]
```

- Math is numbered **per section**, so inserting an equation renumbers — and re-hashes —
  only that section.
- Trailing sentence punctuation inside inline math moves out: `\(A\subseteq M.\)` →
  `[MATH] A\subseteq M [/MATH].` The site's `math-inline-punctuated` spans (`\(A\).`,
  `\(k\)-cell`) keep their punctuation in the prose.
- QED becomes a cue: `<span data-environment-end="proof">` → `[END PROOF]`; a
  `\tag*{\(\square\)}` on a display equation is stripped and the cue follows the block;
  `\blacksquare` → `[END SUBPROOF]`. Real labels like `\tag{$\ast$}` survive.
- Lists render one item per line: `(1) …` (ordered, honours `start`) or `- …`.
- Figures → `[FIGURE: caption|alt]`, TikZ → `[DIAGRAM: title]`; tables and code of 4 lines
  or more leave nothing (not read, not announced); footnotes and citation markup dropped. Each is also a document-level warning so the summary shows which pages lose
  content.
- Normalisation happens in exactly one function (`normalize`): NFC, every whitespace run
  (including NBSP) → one space. It is part of the cache key; treat it as frozen.
- A section's `hash` is of its text with the layout of its formulas left out (`layout_free`, as
  frozen): no white space outside `\text`, no braces around a single token, so that `a^n+b` and
  `a^{n} + b` are one equation to it. Preview and Publish lay the posts' TeX out
  (`scripts/format_math.py`), and that must not write a script again. The glossary's key leaves
  the layout out too. `text`, which the script is written from, keeps the TeX as it stands.

**Sectioning rule.** A section opens at every heading (`h2`–`h6`) and at every numbered
environment paragraph (`<strong>Theorem 2.2.16.</strong> …`, kinds in `ENV_KINDS`;
unnumbered `<strong>Remark.</strong>` also counts, numbered by occurrence). The statement,
its proof, display equations and lists belong to it. The author's transitional prose
between two results is its own `prose` section: after a proof, every paragraph past the
QED; without a proof, the first paragraph that starts a new sentence in a new block (a
paragraph that finishes a display equation, or begins lowercase, still belongs to the
statement). A bold numbered heading such as `**3. Multiplication
rule.**` also opens a section (`numbered-3`, title "3. Multiplication rule"), which runs
until the next one — no prose split. Prose before the first section is `introduction`. A
heading named References/Bibliography is kept but `skip`ped. The name in parentheses after the label is
captured: `Theorem 2.2.20 (Heine–Borel theorem)`. A `prose` section is a cache unit; the
feed and player may fold it into the previous chapter for display.

Section ids: heading `id` as-is; environments `theorem-2-2-16`. Environments have **no
anchor in the HTML yet** (`anchor: null`) — the player and podcast chapters will need one,
which is a one-line change in the site's plugin when we get there.

**JSON** (`--json`): document `url`, `title`, `lang`, `scope`, `published`, `modified`,
`hash`, `math`, `words`, `warnings`, and `sections[]` with `id`, `title`, `kind`, `level`,
`label`, `name`, `anchor`, `skip`, `text`, `hash`, `math`, `words`, `has_proof`.

**Frozen by a test.** `tests/test_skeleton.py` pins the live *2.2. Compact Sets* page
(fixture fetched 2026-09-15): 33 sections / 32 narrated (11 of them `prose`) / 351
equations / 3 726 words / document hash `42afca76…`. If a change to this module moves that hash, every
script would be out of date, and written and recorded again — on purpose only: bump `SKELETON_VERSION`,
update the golden, and stamp the scripts that are current with their page (`source:`, and the glossary's)
with the hash the new version gives that page. Version 5, which took the layout of formulas out of the
hash, was stamped that way on 2026-12-10, and no script was written again. So were, on 2026-12-27, the
scripts of the formulas that lost braces when `format_math.py` began to take out those that do nothing.

## Stage 2 — script

```bash
python3 -m _narrator script  <post.html|URL> --dry-run          # the plan, spends nothing
python3 -m _narrator script  <post.html|URL>                    # writes _narration/<url>/*.md
python3 -m _narrator script  <post.html|URL> --only theorem-2-2-3 --force
python3 -m _narrator phrase  _site --dry-run                    # commas of a newer prompt, no rewording
python3 -m _narrator lecture <post.html|URL> --out-file lecture.md   # everything in reading order
python3 -m _narrator lint    [_narration]                       # what a pattern can see go wrong, no LLM
python3 -m unittest _narrator.tests.test_script                 # bookkeeping, no network
```

`OPENAI_API_KEY` from the environment or `.env` at the repository root (gitignored).
Default model `gpt-5.5`; the lecture pass runs at `reasoning_effort: medium` (`--reasoning`),
the glossary at `low`. One post ≈ 75k input tokens, well under a dollar.

**What it writes** — one directory per post, keyed by the canonical URL path:

```
_narration/2026/07/30/2.-Compact-Sets/
  glossary.md            notation readings fixed for the whole document
  theorem-2-2-3.md       one lecture script per narrated section (front matter + text)
  prose-after-theorem-2-2-3.md
  index.json             reading order, provenance, current/edited flags (derived)
```

**The scripts are the source of truth for the voice stage, and you may edit them.** Each
file's front matter records `source` (the section's skeleton hash), `prompt`
(`PROMPT_VERSION`), `model`, and `body` (hash of the text as generated). On the next run:

| the section's text on the page | the file | result |
|---|---|---|
| unchanged | untouched | left alone |
| unchanged | edited by you | left alone — even after a prompt bump |
| changed | untouched | regenerated |
| changed | edited by you | **kept**, marked `stale: true`; fresh draft written to `<id>.new.md` |
| any | `--force` | regenerated, edited files still kept |

Editing is detected from the body hash, so there is no flag to remember. When the page
changes under a script you edited, resolve it one of three ways: keep yours —
`python3 -m _narrator script <post> --accept <id>` stamps it current (no LLM); take the
draft — move `<id>.new.md` over `<id>.md`; or merge into the draft and move it. Until then
the post is not re-published and the site keeps the previous audio. The glossary is
keyed by the document's set of distinct equations (prose edits never touch it), and a
glossary change does **not** cascade into existing scripts: a reviewed section does not
get worse because an equation was added elsewhere. `--force` re-reads with the new glossary.
CI never forces; to have it write a post's scripts afresh — glossary included, hand edits
gone — delete the post's `_narration/<url>/` directory, and `publish` generates them before
it records.

**The prompt** (`prompts.py`, `lecture-v5`) writes a formal lecture: first person plural,
present tense, the author's order and wording, every equation in words, and nothing added
except what a lecturer needs to speak structure — "Theorem 2.2.20, the Heine–Borel
theorem.", "Proof.", "This completes the proof." for `[END PROOF]`, a lead-in for a display
equation, "We refer to this inclusion as star." after a labelled equation (named after the
sentence that contains it), list items by number, each its own sentence, with a name the author
gives an item said first ("First, extensive: S is contained in c l of S.") and a condition that
covers every item moved into the sentence that opens the list. "We" is only for what the
lecturer adds: the author's "you" stays "you". An arrow chain between stages written in words
is a flow — "from A, through the broker, to B" — never "arrow" or "maps to". A formula is
spoken in phrases: besides the commas that settle its grouping, the script puts one wherever a
lecturer pauses at the board — before the main relation of a long formula, around the range of
a sum or union, before each step of a chain, after a lead-in, before a quantifier that governs
the whole formula ("we have, A is contained in the union, from k equals one to n, of V sub i
k") — because the speech engine slows a formula only by pausing there (stage 3). The notation
glossary is passed to every section so readings stay consistent; each entry is
`symbol — spoken name (note)` — the name is what is said, the note says when a role word ("the
cover U") is needed, and styled letters are told apart by role, never "bold x". The name of a
letter is the letter itself, however often its role word is needed, because a clause that
introduces a symbol by saying what it is says the symbol bare: "let C be the collection of all
closed subsets of X", "let x n be a sequence in M". With the role word, such a clause gives the
role twice and never introduces the symbol — Proposition 1.2.3 of *1.2 Duality and Local
Properties of Sets* went out on 2026-12-04 as "let the closed sets C be the collection of all
closed subsets of X", because its glossary had named `\mathcal C` "the closed sets C" (the
glossary prompt itself still said to "name them by role"). Notation the text
introduces is heard as notation: a name the text gives an object is read as written throughout
("c l of S" for `\operatorname{cl}(S)`, never "closure", the word the text defines with it),
and fixed notation keeps its phrase while its note gives the reading for the sentence that
introduces it ("denoted by A bar", not "the closure of A, denoted by the closure of A"). Bump
`PROMPT_VERSION` when a change should regenerate the unedited scripts; leave it for changes
that only matter going forward.

**Phrasing existing scripts.** `python3 -m _narrator phrase _site` (`--dry-run` first) brings
scripts written under an older prompt up to the phrasing rule without regenerating them: the
model may only insert commas (`PHRASE_SYSTEM`, which shares the rule with the lecture prompt as
`PHRASING`), and `commas_only` checks the result character by character — every word, every
other mark, the commas already there and the paragraph breaks stay where they were. A script
that passes is stamped with the current `PROMPT_VERSION` and its new body hash (`phrased:`
records the day), so `script` and `publish` treat it as current; one the model changes beyond
commas twice is left alone and regenerates as before. Only scripts current with the page are
touched. Hand-edited ones are skipped unless `--include-edited`, which adds the commas and
keeps them protected. This is how `lecture-v5` reached the scripts written under
`lecture-v4` (2026-11-15), so their reviewed wording stayed.

**The lint** (`lint.py`, `python3 -m _narrator lint`; exit status 1 when it finds anything)
checks the rules a pattern can see: a spoken typographical mark or TeX left in a script, a
paragraph that ends inside a sentence, a term said again for its notation ("denoted by the zero
matrix"), and a role word on the symbol a clause introduces — "let", a noun or two, the symbol,
"be", and a predicate that opens with an article or says the noun again ("let the sequence x n
be a sequence in M", "let the family U i, for i in I, be a cover of A"). A subject that reads a
notation ("let the ball of radius r about x be …", "the cardinality of I") is left alone. A
glossary is checked by its own rule: a styled letter, with a prime or a subscript, is named by
the letter, and its role word is in the note. `script` gives a section, and the glossary, one
more try when the draft has a finding, keeps the better draft, and prints what is left as
`LINT`. The rule on role words came with a repair (2026-12-05): sixteen sentences in fourteen
scripts of seven posts, and the glossaries of *1.2 Duality and Local Properties of Sets* and
*1.3 Lattices*, were corrected and stamped with their new body hash (`revised:` records the
day). They count as generated, not as edited by hand, so a later change to their section
regenerates them, and the next `publish` records only those sections again. `PROMPT_VERSION`
did not move: the lint finds the scripts the rule is about, and a bump would have regenerated,
and recorded again, every unedited script.

## Stage 3 — voice

```bash
python3 -m _narrator sample <post.html|URL> --section theorem-2-2-3 --voices cedar,marin,onyx,ash
python3 -m _narrator voice  <post.html|URL> --dry-run            # what would be synthesised
python3 -m _narrator voice  <post.html|URL> --voice cedar --artist "Yeonsol Kim" --album External
python3 -m unittest _narrator.tests.test_voice                   # no network, no ffmpeg
```

Needs `ffmpeg` on PATH (`brew install ffmpeg`) and the OpenAI key. Engine
`gpt-realtime-2.1-mini` (`--model`), default voice `cedar` (`--voice`); the engine gets
`REALTIME_INSTRUCTIONS` — a formal lecturer in a calm, natural voice, who reads every formula at
about three quarters of the speed of the prose and result numbers at normal pace — which is
part of the cache key. Whatever it is told, the model speaks at about 5.6 syllables a second,
formulas and prose alike (measured 2026-11-15 on the published recordings and on seven sampled
directions); asked to slow formulas, it pauses longer, mostly where the script phrases them
(stage 2). Five sections regenerated with both came out 7% slower in formula sentences and 9%
in prose, and two takes of one script differ by up to 9% — a calmer reading overall rather than
a separate tempo for formulas. Asked for a measured pace overall while labels were still spelled
out, it crawled through "1 point 1 point 3"; a formula-only sentence that did not name result
numbers split "Theorem … 2.2.3". Cost ≈ $0.024 per minute of audio; *Compact Sets* is 21 min.

**The Realtime engine** (`realtime.py`, over the stdlib WebSocket client in `wsclient.py`)
replaces `gpt-4o-mini-tts`, which OpenAI shuts down on 2027-01-06. A Realtime model is a
conversational model, not a reader, so it is told to read the script verbatim (`READER`,
reasoning effort `minimal`), and every call compares the model's own transcript of what it
said with the text, word by word: under 0.97 agreement it synthesises again, and after three
tries it refuses rather than return audio that is not the script. Numbers compare spelled out,
and "point" and "sub" are ignored: the model voices labels and subscripts its own way ("x sub
n" where the script says "x n"), which once failed a short definition three times at 0.95.
A run of single letters is one word, up to punctuation, so a symbol the script spells ("c l of
S") passes however the transcript writes it ("CL of S"); without that, one "CL" fails a short
paragraph. The articles "the" and "an" are ignored as well: the model adds one where a script
leaves it out ("to the span of S" for "to span of S"), which failed the proof of Theorem 1.3.18
three times at 0.97; "a" counts, since it also names a scalar. Every result label must also be
in the transcript as written — "Definition 1.3.1", "1 point 3 point 1" or "one point three
point one" — or the paragraph is read again (`unread_labels`): a label is a word or two of a
paragraph, too little for the agreement to notice. Definition 1.3.1 of *1.3 Lattices* went out
on 2026-11-17 read as "Definition one point three", a reading that agrees at 0.995; leaving the
label out altogether still agrees at 0.978. (`gpt-4o-mini-tts` had no
such check, and in testing it sometimes dropped a paragraph's last sentence.) One WebSocket
per paragraph, so no call sees another's conversation. `READER` and the reasoning effort are
part of the cache key too. `--model gpt-4o-mini-tts` still works until the shutdown.

**Recording a section again.** A recording is keyed by what went into it, so a reading the
checks let through is reused for as long as its script stands. To record it again without
touching the text, put `take: 2` (then 3, …) in the script's front matter. The take is part of
that section's key (take 1 adds nothing, so no other key moves), the script does not count as
edited, and `script` keeps the take when it writes the text again. The next `publish` records
that section alone, and the page gets a new key: new immutable URLs, the aliases and chapters
re-pointed. Deleting the recording from the bucket instead does not work: the new audio would
go up under the old keys, where the immutable mp3 stays cached in browsers and at the CDN, and
`publish`, seeing the page key it already published, would not re-point the aliases. Definition
1.3.1 of *1.3 Lattices* is take 2 for that reason.

**Rate limit.** The organisation may spend 40,000 tokens a minute on these models. Two posts
at four sections each — eight calls at once — ran into it (a CI run failed on 2026-10-06);
one post's four calls never have. So at most four calls run at once (`MAX_SESSIONS`), however
many posts and workers are in flight, and a call that is rate limited anyway waits — 5 s,
doubling up to a minute, jittered — and tries again, up to eight times. A wait is not one of
the three reading attempts.

**What gpt-4o-mini-tts recorded is recorded again.** The engine is part of every section key,
so `publish` looks for a page under its Realtime key only: a page gpt-4o-mini-tts recorded is
not found there and is recorded again with Realtime, while one Realtime has recorded stays
published for one HEAD. Until the new recording is uploaded, the committed `audio/<url>.json`
keeps serving the old one.

**What it writes:**

```
_audio/cache/<key>.flac + .json      one per section, lossless; key = AUDIO_VERSION | model |
                                     voice | instructions | (Realtime settings) | script text
_audio/2026/07/30/2.-Compact-Sets.mp3    the page, 128 kbps mono 44.1 kHz, ID3 title/artist/
                                          album + CHAP chapters (ffmpeg writes them; verified)
_audio/2026/07/30/2.-Compact-Sets.json   manifest: every section with start/duration, and the
                                          chapter list
```

`_audio/` is gitignored — the cache is what makes re-assembly free; stage 4 will mirror it
to R2 so a lost disk does not mean paying for synthesis again.

**How the audio is made.** The script of a section is synthesised one paragraph at a time
(the API takes 4096 chars; a paragraph is also the natural unit of a pause), as raw PCM
(24 kHz, 16-bit, mono). Each piece has the engine's own leading/trailing silence trimmed
to 0.1 s, then pieces are joined with 0.6 s of silence between paragraphs (0.3 s inside a
split paragraph) and 1.2 s between sections. Offsets therefore come from sample counts and
are exact. The trim keeps silence the engine made and adds none, and the Realtime engine makes
none before its first word (speech within 15 ms of the first sample in every section measured
on 2026-11-17), so a section's offset is its first spoken sample; the web player starts half a
second earlier (stage 4). The page is loudness-normalised in two passes (`loudnorm`, −16 LUFS, −1.5 dBTP,
linear gain so timing is untouched) and encoded once. For gpt-4o-mini-tts, result labels are
spelled out before synthesis — "Theorem 2.2.3" → "Theorem 2 point 2 point 3", and a section
number that opens a line, "1.1.1 Traders." → "1 point 1 point 1 Traders." — so it can never
say "two two three". The Realtime engine gets them as written: it reads "1.1.1" naturally,
and spelled out it read them slowly, word by word. Only a label with a number of two digits
or more after a point goes in words — "Theorem 2.1.18" → "Theorem two point one point
eighteen" — because the model read such a number digit by digit ("one eight") some of the time. The audio key is the script as written,
so a change to this spelling never re-synthesises existing recordings.

**Chapters** are a page's top-level units (`chapters_for`): its headings where it has them,
each running to the next, and otherwise its statements, with transitional `prose` and proofs
folded into the one before them. The manifest still lists every section with its own offsets,
which is what the in-page player navigates by. Podcast apps list the chapters, and Apple
Podcasts heads the transcript with their titles. Apple asks for chapters of two minutes or more,
a few an hour, and it forms the transcript's paragraphs itself (a VTT marks none). Each header
goes before the first of those paragraphs that starts at or after the chapter's start. A chapter
for every statement (17 in *1.2*, most under a minute) therefore put headers inside statements:
"This completes the proof. Proposition 1.2.3. Let X …" was one paragraph, and the header came
after it. A page's few headings make chapters of a few minutes, and few headers to slip,
though one still can. Changing what makes a chapter means bumping `PAGE_VERSION`: the mp3
carries the chapters (ID3), so every page is assembled again, from the cached sections, with
nothing synthesised.

The voice stage refuses to build a page whose scripts are missing or out of date with the
skeleton — run `script` first.

## Stage 4 — publish

```bash
ruby _tests/test_document_structure.rb                        # the build-time structure pass
python3 -m _narrator publish _site --dry-run                  # state of every post, spends nothing
python3 -m _narrator publish _site/2026/07/30/2.-Compact-Sets.html
python3 -m _narrator publish _site --max-new-minutes 60       # everything (generates missing scripts)
python3 -m unittest discover -s _narrator/tests -t .          # 42 checks, no network
```

Runs **after** `jekyll build`, needs the bucket credentials and (for new posts) the OpenAI
key — environment or `.env`; `AUDIO_BASE_URL` or `narration.audio_url` in `_config.yml` is
the public base of the bucket. The store is any S3-compatible bucket (`store.py`, SigV4
pinned to AWS's vector; R2 verified). `--no-store` writes only the site files.

**Bucket layout** (under `S3_PREFIX` if set):

```
o/<page key>.mp3, o/<page key>.json      immutable, content-addressed — the web player
<url path>.mp3 / .json / .chapters.json  stable aliases — the podcast enclosure
cache/<section key>.flac + .json         mirror of the section cache
```

Posts are processed **two at a time** (`--posts N`) with four sections in flight per post
(`--workers`), so one post's upload overlaps another's synthesis — their Realtime calls share
four sessions (stage 3, rate limit); the section cache is
written atomically and a key is synthesised at most once even when two posts race for it.
Output lines carry the post's slug when more than one post is being handled.

`page_key` is the *audio's* identity — the ordered recordings — so renaming a section
leaves it unchanged and the post still looks published while its manifest names ids the
page no longer has. `--refresh-manifests` compares the two and republishes just the JSON
(the recordings are reused, nothing is synthesised or re-uploaded).

A whole-site run also prunes `audio/*.json` manifests whose page is no longer a post — a
deleted post, or one that moved and left a redirect page at its old URL
(`_plugins/permalinks.rb`) — so the feed cannot keep a ghost episode.

**Moving a page.** Scripts live under `_narration/<url path>/`, so a post whose URL changes
must have its directory moved with it (`git mv`); the scripts are unchanged, so nothing is
generated or synthesised again — the next run writes the manifest at the new URL, re-points
the aliases, and prunes the old manifest. Post URLs are frozen in their front matter, so this
happens only when a post's title, or the textbook it is filed under, no longer gives its URL
(or its `permalink:` is deleted): Publish then freezes the title's URL and moves the directory
itself (`scripts/move_post_urls.py`). The podcast episode's guid never moves:
`_narration/podcast-guids.json` maps a page's new URL to the guid it was first published
with, and the feed then marks it `isPermaLink="false"`; Publish writes that entry too.

A post's `page_key` is its ordered section keys + `PAGE_VERSION` (what assembling makes of them:
mastering and chapters). `publish` costs nothing
when `o/<page key>.json` already exists — one HEAD settles it, and nothing else is probed
(a no-op whole-site run is ~5 s; it used to probe every section of every post, ~300
requests, which is why the CI step took minutes); with
a local `_audio/` page it uploads; otherwise it pulls sections from the mirror, synthesises
only the missing ones (`--max-new-minutes` guards a post), assembles, uploads, mirrors, and
re-points the aliases with a server-side copy. A fresh checkout (CI, another machine) never
pays for audio it already has. Posts with no scripts get them generated (`--no-scripts`
forbids the LLM); posts under 40 words are skipped.

**Into the site, twice:** `audio/<url path>.json` (absolute audio URLs, sections, chapters),
`audio/<url path>.vtt` (the transcript) and, when enabled, `podcast.xml` — written into the built `_site/` for the current deploy
AND into the source tree, which Jekyll copies on every build and which is committed. So a
local `jekyll serve` rebuild never loses them, and Pages serves them even when the
narration step does not run. `--no-source` skips the source-tree copy. (RSS + iTunes + Podcasting 2.0 chapters and transcripts; episode = page,
guid = the page URL it was first published at, enclosure = stable alias, newest first,
same-day pages by URL). An episode is titled by its page without the number
(`feed.episode_title`: "1.2 Duality and Local Properties of Sets" → "Duality and Local
Properties of Sets"), in the feed, the chapters file and the mp3's tags: the feed mixes books,
so a book's numbering means nothing there, and Apple asks for titles without episode numbers.
The site keeps the numbers.

**Structure comes from the page.** `_plugins/document_structure.rb` builds a LaTeX-shaped
tree at build time (`_docs/STRUCTURE.md`); the skeleton reads it instead of matching bold
text, so a section knows its `parent`, its `number`, and — for a proof — what it `proves`.
A statement and its proof are separate sections, as in LaTeX, and the manifest gives a
unit that contains others a `span` covering them. Because the page's audio is one
timeline, every level is playable without synthesising anything twice: a heading plays its
whole part, a statement plays with the proof that follows it, `Proof.` plays alone.

**Which posts get audio.** Only posts whose front matter says `narration: true` (a checkbox in
Obsidian's properties panel; `templates/Jekyll-Post.md` seeds `narration: false`). The layout
turns it into `<meta name="narrate" content="true">`, the skeleton reads it, and `publish`
skips everything else — unchecking a post later removes its manifest and feed entry on the
next publish (nothing in the bucket is deleted); a dry run reports that as `would remove`,
which is what starts the real run in CI. A post with `published: false` gets no audio
either: the deployed site has no page for it, and in Preview's build, which has one, the layout
leaves the meta tag out. Unrelated to the flag, posts under 40 words are skipped too.

**Site integration** (committed alongside): there is no player. `_includes/narration.html`
in `_layouts/post.html` leaves a hidden element carrying the manifest URL;
`assets/js/narration-player.js` fetches it and, only when it exists, makes the page itself
the control surface (`assets/css/narration.css`):

- **click or tap a statement's label** ("Theorem 3.1.1.") → that statement (and its proof)
  is read, then playback stops by itself. Playback begins half a second before the section,
  inside the silence before it (`LEAD_IN`, never into the section before): its audio starts at
  the first spoken sample, and the first moments after a seek are not reliably heard while the
  decoder and the audio output start up (Bluetooth earphones wake) — which made "Definition"
  "finition";
- **click the post title** → the whole post from the start;
- **while playing, one click or tap anywhere** stops (Esc too). Drags and text selections
  are not clicks.

While playing, everything except the section being read fades to grey (labels, links and
equations included — post.css colours those explicitly), the page follows the reading unless
you scrolled in the last 8 s, a 2 px hairline along the top shows progress, and the lock
screen gets play/pause/seek. Labels are found through the ids `main.js` already gives
every labelled statement; numbered headings ("3. Multiplication rule.") get their id from
the page script itself. `cursor: pointer` + a dotted underline on hover mark every label
that has audio, and the block map is rebuilt when `main.js` wraps statements into
`<section>`s. A dropped stream is
reloaded at the same spot, three times, then playback stops cleanly. `_config.yml` gained
`timezone: UTC` (so local builds produce the same URLs as Pages) and a `narration:` block
(author, audio_url, voice, `podcast: true|false` — false drops `podcast.xml` and the head
link — `cover`, the show's artwork, and `category` with `subcategory`, its place in Apple's
list: Science, then Mathematics, which `<itunes:category>` nests in it).

**Artwork.** `narration.cover` gives the feed `<itunes:image>` (and RSS's `<image>`):
`assets/images/podcast-cover-2.png`, the show's name alone in New Computer Modern,
white on black, 3000 px square, which `python3 scripts/podcast_cover.py` draws. Apps keep the
artwork they fetched under its URL, so a new design goes under a new file name. CI writes
`podcast.xml` only when some post's audio changes, so a feed that carries a change to the show
itself (cover, category, title, description, author) is written by hand — `Publisher.write_feed()`, from
the manifests in `audio/` — and committed with it.

**Transcripts.** Every episode carries `<podcast:transcript>`, a WebVTT file at
`audio/<url path>.vtt` that Apple Podcasts shows as "Provided by External" once the show's
Availability in Podcasts Connect is set to *Display transcripts I provide* (otherwise it
transcribes the audio itself). The words are the scripts', which is what was read — every
reading is checked against its script, word by word — one cue a sentence. A section starts
where the manifest says; each recorded piece of a paragraph where the section cache's `parts`
say, so every paragraph starts on the second; within a piece, sentences share its length by
their characters, each with `PAUSE_CHARS` more for its closing pause. Against the pauses in
the audio of two episodes (302 sentence ends inside pieces) a cue starts a median of 0–0.4 s
and in nine cases of ten within 1.3 s of where its sentence does (`transcript.py`).
`publish` writes the transcript of a page it publishes, keeps one made for the same recording
(its page key, in the file's first NOTE) and the same `transcript.VERSION`, and writes none
when a script is not what was recorded. `python3 -m _narrator transcripts` writes those that
are missing or out of date without a built site, from the committed manifests, the scripts
and the section timings (the local cache, else the bucket or, with no keys, its public URL),
then `podcast.xml`: it gave the episodes published before transcripts theirs, and is what to
run after a change to `transcript.py`'s VERSION, since a CI run with no new audio does not.

**Feed determinism.** `podcast.xml` is committed, so it must not change when nothing did:
its `lastBuildDate` is derived from the newest page's `generated` date, never from the
clock. (A clock-based value made CI commit a one-line "change" after every push, which
left the next local push rejected as non-fast-forward.) The "Git" service therefore runs
`git pull --rebase --autostash origin main` before `git push`, aborting the rebase and
notifying if a conflict appears.

**CI** (`.github/workflows/pages.yml`): after the Jekyll build — tests, then a **plan** step
(`publish _site --dry-run`, a few seconds: one HEAD per published post) that decides
whether anything needs generating or removing; only then ffmpeg is installed and `publish _site
--max-new-minutes 60` runs, and generated scripts are committed back to `_narration/`
(`[skip ci]`), together with `audio/**.json` and `podcast.xml`; needs `contents: write`. That
step names `audio` in its `git add`, which fails when the folder is missing, so `audio/.gitkeep`
keeps it in the repository while no post has audio. The steps are skipped until the `S3_BUCKET` secret
exists, so the site deploys as before in the meantime.
A post that fails — a paragraph not read verbatim after three tries, an API that gives up —
is reported with `!!` and keeps its previous audio; the other posts go on, the sections it did
record are mirrored, and the commit step runs even though the publish step failed, so the next
run carries on instead of paying again. Retry with a push or Run workflow, not Re-run: a re-run
checks out the old commit, without what the failed run committed. Narration never holds back
the site: every narration step is `continue-on-error`, the run stays green with a "Narration
failed" warning, and the site deploys; a failed step stops only what depends on it (no paid run
without passing tests and ffmpeg). "Site - Publish" adds "narration failed" to its notification:
the API reports a continue-on-error step as a success, so it looks for "Narration — report a
failure", which runs only then.

**Narration is generated by CI only.** The local workflows (`scripts/site.zsh`, see the
top-level README) never synthesise anything: "Site - Preview" runs the dry run and reports
what CI will generate or remove, "Site - Publish" pushes and then pulls CI's narration commit back, so
the local tree never regenerates — and pays for — what CI already did.
`_narrator/bin/narrate-local.zsh` is still there for a deliberate local run (to hear new
audio before pushing): dry run → `publish _site --max-new-minutes 60` → re-check →
`git add` of the outputs, with notifications; log `~/Library/Logs/External-Jekyll/narration.log`.
Push its result with `[skip narration]` in the message so CI does not redo it.

### Setting it up (once)

1. **Bucket.** Cloudflare R2 → create a bucket (e.g. `external-audio`) → Settings → Public
   access → connect the custom domain `audio.yeonsolkim.com` (the zone must be on Cloudflare;
   the `r2.dev` URL is fine for testing only) → an API token with Object Read & Write on it.
2. **Local `.env`** (gitignored): `S3_ENDPOINT`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`,
   `S3_SECRET_ACCESS_KEY`, `OPENAI_API_KEY`. Set `narration.audio_url` in `_config.yml`.
3. **GitHub → Settings → Secrets**: the same five names.
4. **Per post**: tick `narration` in the front matter when the text is final, then
   `python3 -m _narrator publish _site --dry-run` and, without `--dry-run`, the real thing
   (≈ $0.30 of speech per 20-minute post; scripts are pennies). Review `_narration/**` as
   it lands — edits are honoured forever.
5. **Listen**: Apple Podcasts → File → Follow a Show by URL → `https://yeonsolkim.com/podcast.xml`
   (Overcast: + → Add URL). The in-page player appears on every published post.
6. A running `jekyll serve` must be restarted after the `_config.yml` change.

### Known limits (stages 1–4)

- Diagrams carry only their name (`Commutative diagram`, `Hasse diagram`, or `Diagram`); the TikZ source is not in the
  HTML. If diagrams should be described, the renderer plugin can stamp the source into a
  `data-` attribute and the skeleton will pick it up.
- Custom MathJax macros (`\lowparen`) are not expanded; the script stage will pass the
  macro list from `assets/js/mathjax-config.js` to the model.
- Table-only posts (Greek Alphabet, Timeline, Tenses) and empty stubs come out at 0 words;
  the publish stage should skip anything under a word threshold rather than narrate a cue.
- The mp3 encoder's ~25 ms priming delay is declared in the LAME header (`-write_xing 1`), so
  gapless-aware players land chapters exactly; others are a frame late, which is inaudible.
- A chapter starts at its section's first spoken sample (stage 3), so a podcast app that jumps
  to a chapter, like the page's very first section, has no lead-in before the first word; only
  the web player starts early. Giving the audio one means assembling every page again, which
  `PAGE_VERSION` does without synthesis.
- The stable alias carries `Cache-Control: max-age=300`; a re-narrated page reaches podcast
  apps on their next refresh, the web player immediately (it uses the immutable URL).
