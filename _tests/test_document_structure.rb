#!/usr/bin/env ruby
# frozen_string_literal: true

# Tests for the document-structure pass. The whole site's markup now depends on it, so the
# rules in _docs/STRUCTURE.md are pinned here rather than checked by eye.
#
#   ruby _tests/test_document_structure.rb
#
# It lives outside _plugins/ on purpose: Jekyll loads every .rb file in there, so a test
# file placed beside the plugin runs — and exits — in the middle of a site build.

module Jekyll
  module Hooks
    def self.register(*); end
  end

  def self.logger
    @logger ||= Object.new.tap { |o| def o.warn(*); end }
  end
end

require_relative "../_plugins/document_structure"

D = ExternalDocumentStructure
$failures = 0

def check(label)
  result = yield
  if result
    puts "  ok   #{label}"
  else
    $failures += 1
    puts "  FAIL #{label}"
  end
rescue StandardError => e
  $failures += 1
  puts "  FAIL #{label} — #{e.class}: #{e.message}"
end

def build(html)
  D.transform(html, [])
end

def text(html)
  html.gsub(/<[^>]*>/, " ").gsub(/\s+/, " ").strip
end

# The <section> tree, as "kind:number" paths.
def tree(html)
  out = []
  depth = 0
  html.scan(%r{<section\b([^>]*)>|</section>}) do
    attrs = Regexp.last_match(1)
    if attrs
      kind = attrs[/data-doc="([^"]*)"/, 1]
      number = attrs[/data-number="([^"]*)"/, 1]
      out << ("  " * depth) + [kind, number].compact.join(" ")
      depth += 1
    else
      depth -= 1
    end
  end
  out
end

puts "sectioning"
nested = build(<<~HTML)
  <p><strong>1. First.</strong> Body.</p>
  <p><strong>1.1. Inner.</strong> More.</p>
  <p><strong>2. Second.</strong> Body.</p>
HTML
check("a deeper number nests, a shallower one closes") do
  tree(nested) == ["subsection 1", "  subsubsection 1.1", "subsection 2"]
end
check("the label becomes a heading") do
  nested.include?('role="heading"') && nested.include?('aria-level="3"') && nested.include?('id="sec-1-1"')
end

full_numbers = D.transform(<<~HTML, [], post_number: "1.2")
  <p><strong>1.2.1. Categories.</strong> Consider a function.</p>
  <p><strong>Definition 1.2.1.</strong> A category.</p>
  <p><strong>1.2.2. Morphisms.</strong> Fix a morphism.</p>
HTML
check("full subsection numbers are relative to the post and independent of statements") do
  tree(full_numbers) == ["subsection 1.2.1", "  definition 1.2.1", "subsection 1.2.2"] &&
    full_numbers.include?('id="sec-1-2-1"') && full_numbers.include?('aria-level="2">1.2.1. Categories.')
end

heading = build(%(<p>Intro.</p><h2 id="references">References</h2><ol class="reference"><li>x</li></ol>))
check("a heading opens its own section and the intro stays outside") do
  tree(heading) == ["section"] && heading.index("<p>Intro.</p>") < heading.index("<section")
end

puts "environments"
statement = build(<<~HTML)
  <p><strong>Theorem 2.2.3.</strong> A statement.</p>
  <p><em>Proof.</em> An argument.<span class="qed" data-environment-end="proof">x</span></p>
  <p>Prose after the proof.</p>
HTML
check("a proof is a sibling that points at what it proves") do
  tree(statement) == ["theorem 2.2.3", "proof"] &&
    statement.include?('data-proves="theorem-2-2-3"') &&
    statement.include?('id="proof-theorem-2-2-3"')
end
check("prose after a closed proof is outside both") do
  statement.rindex("Prose after the proof.") > statement.rindex("</section>")
end
check("the statement keeps the id every existing link uses") do
  statement.include?('id="theorem-2-2-3"') && statement.include?('aria-labelledby="theorem-2-2-3"')
end

tight = build(%(<p><strong>Definition 1.</strong> A definition.</p><p>Ordinary prose.</p>))
check("a plain paragraph closes a statement") do
  tight.index("Ordinary prose.") > tight.index("</section>")
end

bridged = build(%(<p><strong>Definition 1.</strong> Text.</p><figure>d</figure><p>Still the definition.</p>))
check("a figure bridges to the paragraph after it") do
  bridged.index("Still the definition.") < bridged.index("</section>")
end

displayed = build(<<~HTML)
  <p><strong>Definition 2.2.19.</strong> A set is bounded if there is R such that</p>

  \\[d(x,y) &lt; R\\]

  <p>for all x, y in A.</p>
  <p>Ordinary prose.</p>
HTML
check("display math bridges to the paragraph that finishes its sentence") do
  displayed.index("for all x, y in A.") < displayed.index("</section>") &&
    displayed.index("Ordinary prose.") > displayed.index("</section>")
end
check("bookkeeping keys are not rendered as attributes") { !displayed.include?(" kind=") }

MARK = %(<div class="post-structural-continuation" aria-hidden="true"></div>)
restarted = build(<<~HTML)
  <p><strong>Example 1.3.5.</strong> The matrices generate since</p>

  \\[A = a_{11} E_{11} + \\cdots.\\]

  #{MARK}

  <p>On the other hand, consider</p>

  \\[B.\\]

  <p>are dependent.</p>
  <ol><li>x</li></ol>
  #{MARK}
  <p>After the list.</p>
HTML
check("two blank lines after display math: same unit, marked for the indent") do
  restarted.include?('<p data-paragraph-continuation="structural">On the other hand') &&
    restarted.index("On the other hand") < restarted.index("</section>")
end
check("one blank line after display math is not marked") do
  restarted.include?("<p>are dependent.</p>")
end
check("two blank lines after a list are marked too") do
  restarted.include?('<p data-paragraph-continuation="structural">After the list.')
end
top_level = build(%(<p>Prose</p>\n\\[x\\]\n#{MARK}\n<p>More prose.</p>))
check("in the body nothing is marked (it is indented anyway)") do
  top_level.include?("<p>More prose.</p>")
end

QED = %(<span class="qed" data-environment-end="proof">x</span>)
SUBQED = %(<span class="qed" data-environment-end="subproof">x</span>)
lemma_in_proof = build(<<~HTML)
  <p><strong>Exercise 1.1.1.</strong> Prove it.</p>
  <p><em>Proof.</em> We now prove a lemma.</p>
  <p><strong>Lemma.</strong> A claim.</p>
  <p><em>Subproof.</em> Suppose not. #{SUBQED}</p>
  <p>By the contrapositive of this lemma, done. #{QED}</p>
  <p><strong>Exercise 1.1.2.</strong> Next.</p>
HTML
check("a lemma and its subproof before the QED stay inside the proof") do
  tree(lemma_in_proof) == ["exercise 1.1.1", "proof", "  lemma", "  proof", "exercise 1.1.2"]
end
check("the paragraph after the subproof is still the proof's, up to its QED") do
  lemma_in_proof.index("By the contrapositive") < lemma_in_proof.index("Exercise 1.1.2") &&
    lemma_in_proof[lemma_in_proof.index("By the contrapositive")..].index("</section>") <
      lemma_in_proof[lemma_in_proof.index("By the contrapositive")..].index("<section")
end
check("the subproof proves the lemma") { lemma_in_proof.include?('data-proves="math-lemma-3"') }

no_qed = build(%(<p><strong>Theorem 1.</strong> A.</p><p><em>Proof.</em> No end marker.</p><p><strong>Lemma 2.</strong> B.</p>))
check("a proof with no QED ahead still ends at the next opener") do
  tree(no_qed) == ["theorem 1", "proof", "lemma 2"]
end

named = build(%(<p><strong>Theorem 2.2.20</strong> (Heine–Borel theorem). Statement.</p>))
check("a parenthesised name is captured") { named.include?('data-name="Heine–Borel theorem"') }

unnumbered = build(%(<p><strong>Remark.</strong> Something.</p>))
check("an unnumbered kind still makes a unit") do
  unnumbered.include?('data-doc="remark"') && unnumbered.include?('id="math-remark-1"')
end

in_part = build(<<~HTML)
  <p><strong>7. Pascal's identity.</strong> A claim.</p>
  <p><em>Proof.</em> An argument.<span data-environment-end="proof">x</span></p>
HTML
check("a proof with no statement before it proves the part it is in") do
  in_part.include?('data-proves="sec-7"') && in_part.include?('id="proof-sec-7"')
end

puts "named environments"
named = build(%(<p><strong>Theorem 1.1.6 (Multiplication rule).</strong> Let A be an event.</p>))
check("a name inside the label is an environment's name, not a run-in heading") do
  tree(named) == ["theorem 1.1.6"] && named.include?('data-name="Multiplication rule"') &&
    named.include?('id="theorem-1-1-6"') && !named.include?('data-doc="paragraph"')
end
check("only the name leaves the bold: number and period stay in the label") do
  named.include?(%(<strong id="theorem-1-1-6" class="math-label-anchor">Theorem 1.1.6 ) +
                 %(<span class="math-statement-name">(Multiplication rule)</span>.</strong>))
end
check("wrapping the name adds no text, not even a space") do
  source = %(<p><strong>Theorem 1.1.6 (Multiplication rule).</strong> Let A be an event.</p>)
  inline = ->(html) { html.gsub(/<[^>]*>/, "").gsub(/\s+/, " ").strip } # as the narrator reads it
  inline.call(build(source)) == inline.call(source)
end

nested_name = build(%(<p><strong>Lemma 2.1 (<span class="math-inline">\\(f(x)\\)</span> bound).</strong> Then.</p>))
check("a name runs to the last parenthesis, so it may hold math with parentheses") do
  tree(nested_name) == ["lemma 2.1"] &&
    nested_name.include?(%(<span class="math-statement-name">(<span class="math-inline">\\(f(x)\\)</span> bound)</span>.</strong>))
end

unnumbered_name = build(%(<p><strong>Remark (On notation).</strong> We write.</p>))
check("an unnumbered environment may carry a name too") do
  tree(unnumbered_name) == ["remark"] && unnumbered_name.include?('data-name="On notation"')
end

trailing_name = build(%(<p><strong>Theorem 2.2.20</strong> (Heine–Borel theorem). Let A.</p>))
check("the older form, the name after the label, is still read") do
  trailing_name.include?('data-name="Heine–Borel theorem"') &&
    !trailing_name.include?("math-statement-name")
end

puts "run-in headings"
run_in = build(<<~HTML)
  <p><strong>Example 1.3.6.</strong> The generating set</p>

  \\[F_n[x]=\\operatorname{span}(\\{1,x\\}).\\]

  <p><strong>Span as the smallest containing subspace.</strong> The next theorem.</p>
  <p><strong>Theorem 1.3.7.</strong> A statement.</p>
  <p>Prose between results.</p>
  <p><strong>Corollary 1.3.8.</strong> Another.</p>
  <p><strong>Span and sums.</strong> More.</p>
  <h2 id="exercises">Exercises</h2>
HTML
check("a bold phrase ending in a period opens a part that holds what follows") do
  tree(run_in) == ["example 1.3.6", "paragraph", "  theorem 1.3.7", "  corollary 1.3.8", "paragraph", "section"]
end
check("it is not bridged into the statement a display equation ends") do
  run_in.index("Span as the smallest") > run_in.index("</section>")
end
check("its label becomes a heading with an id from its title") do
  run_in.include?('id="par-span-as-the-smallest-containing-subspace"') &&
    run_in.include?('id="unit-par-span-as-the-smallest-containing-subspace"') &&
    run_in.include?('data-title="Span as the smallest containing subspace"') &&
    run_in.include?('data-doc="paragraph"') && run_in.include?('role="heading" aria-level="2"')
end

check("a label ending in a number, a headword or an italic phrase is not a heading") do
  [
    "<p><strong>A1.</strong> Consider a set.</p>",
    "<p><strong>Question 1.</strong> Under what conditions?</p>",
    "<p><strong>can</strong> modal verb</p>",
    "<p><em>Note on terms.</em> x</p>"
  ].all? { |html| tree(build(html)).empty? }
end

levels = build(<<~HTML)
  <h2 id="x">X</h2>
  <p><strong>Under a heading.</strong> a</p>
  <p><strong>3. Groups.</strong> b</p>
  <p><strong>Cosets.</strong> c</p>
  <p><strong>4. Rings.</strong> d</p>
  <p><strong>Cosets.</strong> e</p>
HTML
check("it nests one level below its section and any numbered section closes it") do
  tree(levels) == ["section", "  paragraph", "  subsection 3", "    paragraph", "  subsection 4", "    paragraph"]
end
check("its aria-level follows the section it sits in") do
  levels.include?(%(id="par-under-a-heading" class="math-label-anchor doc-heading" role="heading" aria-level="3")) &&
    levels.include?(%(id="par-cosets" class="math-label-anchor doc-heading" role="heading" aria-level="4"))
end
check("a repeated title gets a distinct id") { levels.include?('id="par-cosets-2"') }

steps = build(<<~HTML)
  <p><strong>Theorem 1.</strong> T.</p>
  <p><em>Proof.</em> First.</p>
  <p><strong>Existence.</strong> A.</p>
  <p><strong>Uniqueness.</strong> B.<span class="qed" data-environment-end="proof">x</span></p>
HTML
check("inside a proof that reaches its QED it is a step, not a part") do
  tree(steps) == ["theorem 1", "proof"] && steps.index("Uniqueness.") < steps.rindex("</section>")
end

unfinished = build(<<~HTML)
  <p><strong>Theorem 1.</strong> T.</p>
  <p><em>Proof.</em> No QED here.</p>
  <p><strong>Next part.</strong> A.</p>
HTML
check("it ends a proof that has no QED") { tree(unfinished) == ["theorem 1", "proof", "paragraph"] }

prose = build(<<~HTML)
  <p><strong>A part.</strong> It contains</p>
  <ol><li>x</li></ol>
  #{MARK}
  <p>A new paragraph.</p>
HTML
check("its prose is body prose, so a structural continuation is not marked") do
  !prose.include?("data-paragraph-continuation")
end
numbered_prose = build(<<~HTML)
  <p><strong>1. A part.</strong> It contains</p>
  <ol><li>x</li></ol>
  #{MARK}
  <p>A new paragraph.</p>
HTML
check("a numbered section's prose is body prose too, so it is not marked either") do
  !numbered_prose.include?("data-paragraph-continuation")
end

puts "figures"
DIAGRAM = %(<figure class="commutative-diagram" data-tikzcd-hash="0">\n<svg aria-label="Diagram"></svg>\n</figure>)
CAPTION = %(<p><strong>Figure 1.1.1.</strong> A basis at <span class="math-inline">\\(x\\)</span></p>)
captioned = build("<p>See Figure 1.1.1.</p>\n\n#{DIAGRAM}\n\n#{CAPTION}\n\n<p>The next paragraph.</p>")
check("a diagram and the caption right under it are one figure") do
  captioned.include?(%(<figure class="captioned-figure" data-number="1.1.1" id="unit-figure-1-1-1">\n) +
                     %(<div class="commutative-diagram" data-tikzcd-hash="0">\n<svg aria-label="Diagram"></svg>\n</div>\n) +
                     %(<figcaption><strong id="figure-1-1-1" class="figure-label">Figure 1.1.1.</strong> ) +
                     %(<span class="figure-text">A basis at <span class="math-inline">\\(x\\)</span></span></figcaption>\n</figure>)) &&
    captioned.include?("<p>See Figure 1.1.1.</p>") && captioned.include?("<p>The next paragraph.</p>")
end
check("a caption may be its label alone") do
  build("#{DIAGRAM}<p><strong>Figure 1.1.1</strong></p>")
    .include?(%(<figcaption><strong id="figure-1-1-1" class="figure-label">Figure 1.1.1</strong></figcaption>))
end
check("a diagram without a caption stays as it was") do
  build("<p>a</p>\n#{DIAGRAM}\n<p>b</p>") == "<p>a</p>\n#{DIAGRAM}\n<p>b</p>"
end
floated = build("<p><strong>Theorem 1.</strong> T.</p>#{DIAGRAM}#{CAPTION}<p>Prose.</p>")
check("it is no part of the statement before it and does not bridge to the next paragraph") do
  tree(floated) == ["theorem 1"] && floated.index("</section>") < floated.index("captioned-figure")
end
in_proof = build("<p><em>Proof.</em> See Figure 1.1.1.</p>#{DIAGRAM}#{CAPTION}<p>Done. #{QED}</p>")
check("a proof it interrupts goes on to its QED") do
  tree(in_proof) == ["proof"] && in_proof.index("captioned-figure") < in_proof.index("</section>")
end
tex = build(<<~'HTML')
  <p>Text</p>

  \[a\]

  \[\begin{tikzpicture}
    \node (a) {$x$\\[1pt] b};
    \draw[-&gt;] (a) -- (1,0);
  \end{tikzpicture}\]

  <p><strong>Figure 2.1.</strong> C</p>
HTML
check("a diagram left as TeX (the book's build) is captioned too, and only the diagram") do
  tex.include?("\\[a\\]") && tex.index("\\[a\\]") < tex.index("<figure") &&
    tex[/<figure.*<figcaption>/m].include?("\\[\\begin{tikzpicture}\n") && tex.scan("\\]").length == 2
end
warnings = []
alone = D.transform("<p>a</p>#{CAPTION}", warnings)
check("a caption with no diagram above it is left alone and reported") do
  alone == "<p>a</p>#{CAPTION}" && warnings == ["Figure 1.1.1 has no diagram above its caption"]
end
warnings = []
D.transform("<p><strong>Definition 1.1.1.</strong> a</p>#{DIAGRAM}#{CAPTION}<p><strong>Theorem 1.1.2.</strong> b</p>", warnings)
check("figures have a counter of their own") { warnings.empty? }
D.transform("#{DIAGRAM}#{CAPTION}#{DIAGRAM}#{CAPTION}", warnings)
check("a figure number that repeats is reported") { warnings == ["1.1.1 follows 1.1.1"] }
check("no text is added, removed or reordered") do
  text(captioned) == text("<p>See Figure 1.1.1.</p>\n\n#{DIAGRAM}\n\n#{CAPTION}\n\n<p>The next paragraph.</p>")
end

puts "what must not change"
source = <<~HTML
  <p><strong>1. Part.</strong> Body with <span class="math-inline">\\(x\\)</span>.</p>
  <p><strong>Theorem 1.1.</strong> A statement.</p>
  <p><em>Proof.</em> Done.<span data-environment-end="proof">x</span></p>
  <h2 id="references">References</h2>
HTML
check("no text is added, removed or reordered") { text(build(source)) == text(source) }
check("every section opened is closed") do
  built = build(source)
  built.scan(/<section\b/).length == built.scan(%r{</section>}).length
end

puts "footnotes"
source = <<~HTML
  <h2 id="a">A</h2>
  <p><strong>Run-in.</strong> Text<sup id="fnref:1"><a href="#fn:1" class="footnote" rel="footnote" role="doc-noteref">1</a></sup>.</p>
  <div class="footnotes" role="doc-endnotes">
    <ol>
      <li id="fn:1"><p>A note.</p></li>
    </ol>
  </div>
HTML
built = build(source)
check("footnotes sit at the foot of the body, after every section closes") do
  built.rindex("</section>") < built.index(%(<div class="footnotes"))
end
check("footnotes text is kept") { text(built) == text(source) }

source = <<~HTML
  <p>Text<sup id="fnref:1"><a href="#fn:1" class="footnote" rel="footnote" role="doc-noteref">1</a></sup>.</p>
  <h2 id="references">References</h2>
  <ol class="reference"><li>A book.</li></ol>
  <div class="footnotes" role="doc-endnotes">
    <ol>
      <li id="fn:1"><p>A note.</p></li>
    </ol>
  </div>
HTML
built = build(source)
check("the reference list follows the footnotes, and nothing else moves") do
  built.index(%(<div class="footnotes")) < built.index(%(<section)) &&
    text(built) == "Text 1 . A note. References A book." && tree(built) == ["section"]
end
check("without footnotes the reference list stays where it is") do
  kept = build(%(<p>Text.</p><h2 id="references">References</h2><ol class="reference"><li>x</li></ol><p>After.</p>))
  text(kept) == "Text. References x After."
end

puts "numbering is read, not generated"
warnings = []
D.transform(<<~HTML, warnings)
  <p><strong>Definition 2.2.1.</strong> a</p>
  <p><strong>Theorem 2.2.2.</strong> b</p>
  <p><strong>Exercise 2.2.1.</strong> c</p>
HTML
check("statements share a counter, exercises keep their own") { warnings.empty? }

puts "bare exercise numbers"
warnings = []
bare_exercises = D.transform(<<~HTML, warnings)
  <h2 id="introduction">Introduction</h2>
  <p><strong>1.</strong> A numbered part.</p>
  <h2 id="exercises">Exercises</h2>
  <p><strong>1.</strong> First exercise.</p>
  <p><em>Proof.</em> Argument. <span data-environment-end="proof">QED</span></p>
  <p><strong>2.</strong> Second exercise.</p>
  <h2 id="notes">Notes</h2>
  <p><strong>2.</strong> Another numbered part.</p>
HTML
check("bare integers are exercises only inside the Exercises heading") do
  tree(bare_exercises) == ["section", "  subsection 1", "section", "  exercise 1",
                           "  proof", "  exercise 2", "section", "  subsection 2"] && warnings.empty?
end
check("a bare exercise keeps its anchor and its proof association") do
  bare_exercises.include?('id="exercise-1" class="math-label-anchor">1.</strong>') &&
    bare_exercises.include?('data-proves="exercise-1"') &&
    bare_exercises.include?('id="proof-exercise-1"')
end
check("numbered titles and dotted numbers remain sections under Exercises") do
  tree(build('<h2 id="exercises">Exercises</h2>' \
             '<p><strong>1. Hints.</strong> A part.</p>' \
             '<p><strong>1.1.</strong> A subpart.</p>')) ==
    ["section", "  subsection 1", "    subsubsection 1.1"]
end
exercise_document = Struct.new(:data, :content, :collection, :relative_path).new(
  { "title" => "Exercises" },
  '<p><strong>1.</strong> Do it.</p><p><em>Proof.</em> Argument.</p>' \
    '<h2 id="references">References</h2><p><strong>2.</strong> A numbered part.</p>',
  Struct.new(:label).new("posts"), "exercises.md"
)
D.process(exercise_document)
check("an Exercises post recognises bare numbers before its first heading") do
  tree(exercise_document.content) == ["exercise 1", "proof", "section", "  subsection 2"] &&
    exercise_document.content.include?('data-proves="exercise-1"')
end

warnings = []
D.transform(%(<p><strong>Theorem 3.</strong> a</p><p><strong>Definition 2.</strong> b</p>), warnings)
check("a number that goes backwards is reported") { warnings.length == 1 }

puts "domain"
document = Struct.new(:data, :content, :collection, :relative_path).new(
  { "category_path" => ["3. English", "2. Dictionary"] }, "<p><strong>1. Word.</strong> x</p>",
  Struct.new(:label).new("posts"), "x.md"
)
D.process(document)
check("every category is structured, English included") do
  document.content.include?(%(data-number="1")) && document.data["document_structure"] == true
end

puts(($failures.zero? ? "\nall checks passed" : "\n#{$failures} failed"))
exit($failures.zero? ? 0 : 1)
