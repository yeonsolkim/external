#!/usr/bin/env ruby
# frozen_string_literal: true

# Tests for where the tikzcd renderer puts a diagram in the Markdown around it, checked on
# kramdown's HTML, and for how it draws the characters in one. LaTeX is not run: a stand-in SVG
# takes the place of the compiled one.
#
#   ruby _tests/test_tikzcd_renderer.rb
#
# Like test_document_structure.rb, it lives outside _plugins/ so a site build never runs it.

require "kramdown"
require "kramdown-parser-gfm"
require_relative "../_plugins/inline_math_preprocessor"
require_relative "../_plugins/tikzcd_renderer"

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

class StubProcessor < ExternalTikzcdRenderer::Processor
  # What LaTeX would have been given.
  def environments
    @environments ||= []
  end

  private

  def cached_svg(environment)
    environments << environment
    svg = %(<svg width="20pt" height="10pt" viewBox="0 0 20 10">\n<path d="M0 5H20"/>\n</svg>)
    [svg, Digest::SHA256.hexdigest(environment)]
  end
end

# Runs no LaTeX: each run writes the next of the aux files it is given.
class RunCounter < ExternalTikzcdRenderer::Processor
  def runs(environment, *auxes)
    @auxes = auxes
    @runs = 0
    Dir.mktmpdir { |directory| typeset(directory, environment) }
    @runs
  end

  private

  def run_command(_command, directory, _label)
    File.write(File.join(directory, "diagram.aux"), @auxes[@runs])
    @runs += 1
  end
end

Site = Struct.new(:config, :source)
Item = Struct.new(:relative_path)

# Jekyll's kramdown settings: GFM input, its default, and the site's math engine.
def processor
  StubProcessor.new(Site.new({}, Dir.pwd), Item.new("test.md"))
end

def html(markdown)
  Kramdown::Document.new(processor.render(markdown), input: "GFM", hard_wrap: false, math_engine: "mathjax").to_html
end

def name(markdown)
  html(markdown)[/<svg [^>]*aria-label="([^"]*)"/, 1]
end

# The diagrams of a page, as the build gets them: after the inline-math step.
def environments_after_inline_math(markdown)
  renderer = processor
  renderer.render(ExternalInlineMathPreprocessor.protect(markdown).first)
  renderer.environments
end

def indent(block, spaces)
  block.gsub(/^(?=.)/, " " * spaces)
end

def list_around(block)
  "1. first\n\n2. second\n\n#{indent(block, 3)}\n3. third\n"
end

def figure_in_item?(html, number)
  items = html.scan(%r{<li>(.*?)</li>}m).flatten
  items.each_index.map { |index| items[index].include?("commutative-diagram") } ==
    items.each_index.map { |index| index == number - 1 }
end

DIAGRAM = <<~'MD'
  $$
  \begin{tikzcd}
  A \arrow[r] & B
  \end{tikzcd}
  $$
MD

FENCED_DIAGRAM = <<~'MD'
  ```tikzcd
  A \arrow[r] & B
  ```
MD

DIAGRAMS_AMONG_MATH = <<~'MD'
  $$
  \begin{tikzcd}
  A \arrow[r] & B
  \end{tikzcd}
  \quad \text{or} \quad
  \begin{tikzcd}
  B \arrow[r] & A
  \end{tikzcd}
  $$
MD

PICTURE = <<~'MD'
  $$
  \begin{tikzpicture}
  \node (a) at (0,0) {$a$};
  \end{tikzpicture}
  $$
MD

HASSE_DIAGRAM = PICTURE.sub("{tikzpicture}", "{tikzpicture}[hasse]")

PICTURES_AMONG_MATH = <<~'MD'
  $$
  \begin{tikzpicture}[hasse]
  \node (a) at (0,0) {$a$};
  \end{tikzpicture}
  \quad \text{and} \quad
  \begin{tikzpicture}[hasse]
  \node (b) at (0,0) {$b$};
  \end{tikzpicture}
  $$
MD

MATRIX = <<~'MD'
  $$
  A =
  \begin{pNiceMatrix}[first-row]
  x & \Cdots & z \\
  a & \Cdots & c
  \end{pNiceMatrix},
  $$
MD

puts "list items"
{ "a display formula" => DIAGRAM,
  "a fenced block" => FENCED_DIAGRAM,
  "a formula with diagrams among other math" => DIAGRAMS_AMONG_MATH,
  "a tikzpicture" => PICTURE,
  "a formula with tikzpictures among other math" => PICTURES_AMONG_MATH,
  "a formula with a matrix of nicematrix" => MATRIX }.each do |form, block|
  output = html(list_around(block))
  check("#{form} in an item stays in that item") { figure_in_item?(output, 2) }
  check("#{form} in an item does not restart the list") do
    output.scan("<ol>").size == 1 && output.scan("<li>").size == 3
  end
end

nested = html("1. outer\n\n   - inner\n\n#{indent(DIAGRAM, 5)}\n   - inner again\n\n2. outer again\n")
check("a diagram in a nested item stays in it") do
  inner = nested[%r{<ul>(.*?)</ul>}m, 1].to_s
  figure_in_item?(inner, 1) && nested.scan("<ol>").size == 1 && nested.scan("<li>").size == 4
end

puts "top level"
top = html("Text.\n\n#{DIAGRAM}\nMore text.\n")
check("a diagram between paragraphs stays a block of its own") do
  top.match?(/^<figure class="commutative-diagram"/) && !top.include?("<pre") &&
    top.scan("<p>").size == 2
end
check("a tikzpicture is rendered in a page that has no tikzcd") do
  html("Text.\n\n#{PICTURE}\nMore text.\n").match?(/^<figure class="commutative-diagram"/)
end
check("a tikzpicture's options may run over several lines") do
  picture = "\\begin{tikzpicture}[\n  scale=.7\n]\n\\end{tikzpicture}"
  environments_after_inline_math("$$\n#{picture}\n$$\n") == [picture]
end

puts "names"
check("a tikzcd diagram is a commutative diagram") { name(DIAGRAM) == "Commutative diagram" }
check("a tikzpicture is a diagram") { name(PICTURE) == "Diagram" }
check("the hasse style makes it a Hasse diagram") { name(HASSE_DIAGRAM) == "Hasse diagram" }
check("the hasse style may sit among other options") do
  name(PICTURE.sub("{tikzpicture}", "{tikzpicture}[scale=.7, hasse]")) == "Hasse diagram"
end
check("pictures among other math keep the style's name") { name(PICTURES_AMONG_MATH) == "Hasse diagram" }
check("a formula with a matrix of nicematrix is a matrix") { name(MATRIX) == "Matrix" }
check("no diagram has a title, which a browser would show in a tooltip") do
  [DIAGRAM, FENCED_DIAGRAM, DIAGRAMS_AMONG_MATH, PICTURE, HASSE_DIAGRAM, PICTURES_AMONG_MATH, MATRIX]
    .none? { |markdown| html(markdown).match?(/<title|\btitle=/) }
end
check("a diagram begins with a box as big as it, which draws nothing, for an iPad's selection") do
  html(DIAGRAM).match?(%r{<svg [^>]*viewBox="0 0 20 10">\s*<rect class="selection-box" x="0" y="0" width="20" height="10" fill="none"\s*/>\s*<path })
end
check("the Obsidian plugin gives a diagram nothing Obsidian or Chromium shows in a tooltip") do
  plugin = File.read(File.expand_path("../_posts/.obsidian/plugins/tikzcd-preview/main.js", __dir__), encoding: "UTF-8")
  !plugin.match?(/createElementNS\([^)]*"title"|setAttribute\(\s*"(?:aria-label|title)"/)
end

puts "matrices of nicematrix"
check("a formula with one goes to LaTeX whole, with its other math and its punctuation") do
  environments_after_inline_math("Text $b$.\n\n#{MATRIX}\nMore.\n") ==
    ["$\\displaystyle\n#{MATRIX[/A =.*,/m]}\n$"]
end
check("a formula with MathJax's own matrix stays MathJax's") do
  environments_after_inline_math(MATRIX.gsub("NiceMatrix", "matrix").gsub("\\Cdots", "\\dots")).empty?
end
check("its SVG has the class whose lines take the text's colour, and a diagram's has not") do
  html(MATRIX).include?("commutative-diagram__svg--matrix") && !html(DIAGRAM).include?("--matrix")
end
check("a diagram with one in a node stays a diagram") do
  picture = PICTURE.sub("{$a$}", "{$\\begin{bNiceMatrix} a \\end{bNiceMatrix}$}")
  name(picture) == "Diagram" && !html(picture).include?("--matrix")
end
check("the Obsidian plugin looks for the same ones") do
  File.read(File.expand_path("../_posts/.obsidian/plugins/tikzcd-preview/main.js", __dir__))
      .include?("/#{ExternalTikzcdRenderer::NICEMATRIX_BEGIN_PATTERN.source}/;")
end

puts "math in node text"
[0, 3, 4, 5].each do |spaces|
  check("it reaches LaTeX from a block indented #{spaces} spaces") do
    markdown = "1. item\n\n#{indent(PICTURE, spaces)}\nAfter $b$.\n"
    environments_after_inline_math(markdown).first&.include?("{$a$}")
  end
end

puts "documents"
check("a lone tikzpicture is typeset as its own picture, with the whole of a frame's line") do
  processor.send(:latex_document, "\\begin{tikzpicture}\n\\end{tikzpicture}").include?("[tikz,border=0.2pt]")
end
check("two pictures in a formula stay on one page") do
  renderer = processor
  renderer.render(PICTURES_AMONG_MATH)
  !renderer.send(:latex_document, renderer.environments.first).include?("[tikz,")
end
check("the text of a tikzpicture, and of nothing else, has the size of the page's") do
  text = "\\renewcommand\\rmdefault{posttext}"
  renderer = processor
  renderer.render(PICTURES_AMONG_MATH)
  processor.send(:latex_document, "\\begin{tikzpicture}\n\\end{tikzpicture}").include?(text) &&
    !processor.send(:latex_document, "\\begin{tikzcd}\n\\end{tikzcd}").include?(text) &&
    !renderer.send(:latex_document, renderer.environments.first).include?(text)
end
check("the Obsidian plugin adds to TikZ what the site's documents add") do
  File.read(File.expand_path("../_posts/.obsidian/plugins/tikzcd-preview/main.js", __dir__))
      .include?("String.raw`\n#{ExternalTikzcdRenderer::TIKZ_PREAMBLE}\n`")
end

check("only a formula with a matrix of nicematrix loads the package and what goes with it") do
  own = ["\\usepackage{nicematrix}", ExternalTikzcdRenderer::NICEMATRIX_PREAMBLE]
  renderer = processor
  renderer.render(MATRIX)
  document = renderer.send(:latex_document, renderer.environments.first)
  diagram = processor.send(:latex_document, "\\begin{tikzcd}\n\\end{tikzcd}")
  own.all? { |part| document.include?(part) } && own.none? { |part| diagram.include?(part) }
end
check("the Obsidian plugin adds the same") do
  File.read(File.expand_path("../_posts/.obsidian/plugins/tikzcd-preview/main.js", __dir__))
      .include?("String.raw`\n#{ExternalTikzcdRenderer::NICEMATRIX_PREAMBLE}\n`")
end
check("it defines all of MathJax's macros (mathjax-config.js)") do
  config = File.read(File.expand_path("../assets/js/mathjax-config.js", __dir__), encoding: "UTF-8")
  names = config[/\bmacros:\s*\{(.*?)\n\s*\}/m, 1].scan(/^\s*([A-Za-z]+)\s*:/).flatten
  names.any? && names.all? { |name| ExternalTikzcdRenderer::NICEMATRIX_PREAMBLE.include?("\\newcommand\\#{name}") }
end
check("the star is the book's (site-macros.tex, drawn by white_star.py)") do
  book = File.read(File.expand_path("../scripts/book/site-macros.tex", __dir__), encoding: "UTF-8")
  star = book[/% >>> drawn by.*?\n(.*?)\s*% <<< drawn by/m, 1].lines.map(&:strip).reject { |line| line.start_with?("%") }
  star.any? && star.all? { |line| ExternalTikzcdRenderer::NICEMATRIX_PREAMBLE.include?(line) }
end

puts "runs of LaTeX"
matrix = "$\\displaystyle\n\\begin{pNiceMatrix} a \\end{pNiceMatrix}\n$"
counter = RunCounter.new(Site.new({}, Dir.pwd), Item.new("test.md"))
check("a diagram takes one") { counter.runs("\\begin{tikzcd}\n\\end{tikzcd}", "1") == 1 }
check("a matrix takes another until the aux file stays as it was") do
  counter.runs(matrix, "1", "1") == 2 && counter.runs(matrix, "1", "2", "2") == 3
end
check("a matrix whose aux file never settles takes no more than the limit") do
  counter.runs(matrix, "1", "2", "3", "4", "5") == ExternalTikzcdRenderer::LATEX_RUNS
end

puts "characters"
DVISVGM_FONTS = <<~CSS
  text.f0 {font-family:newcmsy10;font-size:10px}
  text.f1 {font-family:newcmr10;font-size:10px}
  text.f2 {font-family:cmtt10;font-size:5px}
  text.f3 {font-family:cmex10;font-size:10px}
CSS

# What dvisvgm writes: the glyphs, then each place one is drawn.
def drawn(*uses)
  glyphs = uses.map(&:last).uniq.map { |glyph| "<path id='#{glyph}' d='M1 1H2Z'/>\n" }
  places = uses.map { |x, y, glyph| "<use x='#{x}' y='#{y}' xlink:href='##{glyph}'/>\n" }
  processor.send(:draw_characters, "<defs>\n#{glyphs.join}</defs>\n<g>\n#{places.join}</g>\n", DVISVGM_FONTS)
end

symbol = drawn([3, 4, "g0-66"])
check("a symbol keeps its place and takes New Computer Modern's outline at its font's size") do
  symbol.include?("<use x='3' y='4' xlink:href='#g0-66'/>") && symbol.include?("d='M5.77-3.88V-3.9C6.66-4.33")
end
check("it takes MathJax's stroke at that size") do
  symbol.include?(%(style="stroke-width:calc(var(--tikzcd-glyph-stroke, 0px) * 10)"))
end
check("a glyph without such an outline stays Computer Modern's, with a stroke that makes up its weight") do
  drawn([3, 4, "g2-66"]).include?(
    %(<path id='g2-66' style="stroke-width:calc(var(--tikzcd-cm-glyph-stroke, 0px) * 5)" d='M1 1H2Z'/>)
  )
end
check("a piece of a tall delimiter stays Computer Modern's, heavy enough with MathJax's stroke") do
  drawn([3, 4, "g3-48"]).include?(
    %(<path id='g3-48' style="stroke-width:calc(var(--tikzcd-glyph-stroke, 0px) * 10)" d='M1 1H2Z'/>)
  )
end
# A bracket as TeX builds one: its top, a length of its bar, its bottom, the bar a rectangle.
def bracket(*uses, scaled: nil)
  pieces = { "g3-50" => "M3 18H4V0H7V-1H3V18Z", "g3-54" => "M3 6H4V0H3V6Z", "g3-52" => "M3 18H7V17H4V0H3V18Z" }
  glyphs = pieces.map { |glyph, outline| "<path id='#{glyph}' d='#{outline}'/>\n" }
  glyphs += pieces.keys.map { |glyph| "<use id='#{glyph.sub('g3', 'g4')}' xlink:href='##{glyph}' transform='scale(#{scaled})'/>\n" } if scaled
  places = uses.map { |x, y, glyph| "<use x='#{x}' y='#{y}' xlink:href='##{glyph}'/>\n" }
  fonts = "#{DVISVGM_FONTS}  text.f4 {font-family:cmex10;font-size:5px}\n"
  processor.send(:draw_characters, "<defs>\n#{glyphs.join}</defs>\n<g>\n#{places.join}</g>\n", fonts)
end

tall = bracket([1, 2, "g3-50"], [1, 20, "g3-54"], [1, 26, "g3-52"])
check("the pieces of a tall delimiter are drawn as one, where its top was") do
  tall.scan("<use").size == 1 && tall.include?("<use x='1' y='2' xlink:href='#delimiter1'/>")
end
check("its path is one polygon around the pieces in their places, with MathJax's stroke") do
  tall.include?(
    %(<path id='delimiter1' style="stroke-width:calc(var(--tikzcd-glyph-stroke, 0px) * 10)" ) +
    %(d='M4 0H7V-1H3V42H7V41H4V0Z'/>)
  )
end
check("and the pieces drawn apart are gone") { !tall.include?("g3-") }
check("a delimiter at another size is drawn at that size") do
  bracket([1, 2, "g4-50"], [1, 11, "g4-54"], [1, 14, "g4-52"], scaled: 0.5).include?(
    %(<path id='delimiter1' style="stroke-width:calc(var(--tikzcd-glyph-stroke, 0px) * 5)" ) +
    %(d='M2 0H3.5V-0.5H1.5V21H3.5V20.5H2V0Z'/>)
  )
end
check("a floor, lengths of bar on its bottom, is one polygon too") do
  bracket([1, 2, "g3-54"], [1, 8, "g3-54"], [1, 14, "g3-52"]).include?("d='M4 0H3V30H7V29H4V0Z'/>")
end
check("two delimiters one above the other at one place are two polygons") do
  bracket([1, 2, "g3-50"], [1, 20, "g3-54"], [1, 26, "g3-52"], [1, 50, "g3-50"], [1, 68, "g3-54"], [1, 74, "g3-52"])
    .include?("d='M4 0H7V-1H3V42H7V41H4V0ZM4 48H7V47H3V90H7V89H4V48Z'/>")
end
check("pieces with curves, as a parenthesis's, stay parts of the path as they are") do
  glyphs = { "g3-48" => "M3 18C3 9 5 3 8 0H9C6 3 4 9 4 18Z", "g3-66" => "M3 6C3 5 4 5 4 6V0H3Z" }
  defs = glyphs.map { |glyph, outline| "<path id='#{glyph}' d='#{outline}'/>\n" }.join
  places = "<use x='1' y='2' xlink:href='#g3-48'/>\n<use x='1' y='20' xlink:href='#g3-66'/>\n"
  processor.send(:draw_characters, "<defs>\n#{defs}</defs>\n<g>\n#{places}</g>\n", DVISVGM_FONTS)
           .include?("d='M3 18C3 9 5 3 8 0H9C6 3 4 9 4 18ZM3 24C3 23 4 23 4 24V18H3Z'/>")
end
check("two delimiters alike share a path, and one beside another stays apart") do
  pair = bracket([1, 2, "g3-50"], [1, 20, "g3-54"], [1, 26, "g3-52"], [9, 2, "g3-50"], [9, 20, "g3-54"], [9, 26, "g3-52"])
  pair.scan("<path id='delimiter").size == 1 &&
    pair.include?("<use x='1' y='2' xlink:href='#delimiter1'/>\n<use x='9' y='2' xlink:href='#delimiter1'/>")
end
check("a lone piece is drawn as it was") do
  bracket([1, 2, "g3-54"]).include?("<use x='1' y='2' xlink:href='#g3-54'/>")
end

words = drawn([0, 5, "g1-65"], [7.5, 5, "g1-38"], [20, 5, "g1-66"], [0, 17, "g1-12"])
check("text is text again, its characters where TeX put them, its words apart, a line to an element") do
  attributes = %(font-size="10" font-style="normal" font-weight="normal" fill="currentColor")
  words.include?(%(<text x="0 7.5 20 20" y="5" #{attributes}>A&amp; B</text>\n<text x="0" y="17" #{attributes}>ﬁ</text>\n))
end
check("the glyphs of the text are gone") { !words.include?("g1-") }
check("text with an accent, which no <text> can place, stays drawn") do
  accented = drawn([0, 5, "g1-19"], [0, 5, "g1-101"])
  accented.include?("<use x='0' y='5' xlink:href='#g1-19'/>") && !accented.include?("<text")
end
check("text and math side by side keep to themselves") do
  mixed = drawn([0, 5, "g1-65"], [10, 5, "g0-66"], [20, 5, "g1-66"])
  mixed.scan("<text").size == 2 && mixed.scan("<use").size == 1
end

puts "boxes of matrices"
# A formula's SVG, its box at TeX's place for it, and the glyph g0-1, 5 wide and 4 high.
def boxed(*drawn)
  <<~SVG
    <svg version='1.1' xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' width='20pt' height='10pt' viewBox='-72 -72 20 10'>
    <defs>
    <path id='g0-1' d='M0 0H5V-4H0Z'/>
    <use id='g1-1' xlink:href='#g0-1' transform='scale(2)'/>
    </defs>
    <g id='page1'>
    #{drawn.join("\n")}
    </g>
    </svg>
  SVG
end

def box(*drawn)
  processor.send(:fit_to_drawing, boxed(*drawn))[/<svg[^>]* width='([^']*)' height='([^']*)' viewBox='([^']*)'/]
  Regexp.last_match.captures
end

inside = "<use x='-70' y='-65' xlink:href='#g0-1'/>"
check("a formula within its box keeps it") { processor.send(:fit_to_drawing, boxed(inside)) == boxed(inside) }
check("the box grows up to a brace above it, drawn in a picture of PGF's") do
  brace = "<g transform='translate(-60,-80)scale(1,-1)'>\n<path d='M0 0L4 3' fill='none'/>\n</g>"
  box(inside, brace) == ["20pt", "21.2pt", "-72 -83.2 20 21.2"]
end
check("and down and to the left for what is there") do
  arrow = "<g transform='matrix(0,-1,1,0,-75,-60)'>\n<path d='M0 0H-3' fill='none'/>\n</g>"
  box(inside, arrow) == ["23.2pt", "15.2pt", "-75.2 -72 23.2 15.2"]
end
check("and to a glyph drawn at another size, and to a rule") do
  box("<use x='-55' y='-62' xlink:href='#g1-1'/>") == ["27pt", "10pt", "-72 -72 27 10"] &&
    box("<rect x='-72' y='-60' height='.4' width='10'/>") == ["20pt", "12.4pt", "-72 -72 20 12.4"]
end
check("only a formula with a matrix of nicematrix has its box measured") do
  probe = Class.new(StubProcessor) do
    def fit_to_drawing(_svg) = raise("measured")
    def cached_svg(environment) = [compile_svg(environment), "0" * 64]
    def run_command(_command, directory, _label) = %w[diagram.svg fonts.svg diagram.aux].each { |file| File.write(File.join(directory, file), "") }
  end
  renderer = probe.new(Site.new({}, Dir.pwd), Item.new("test.md"))
  diagram = (renderer.send(:compile_svg, "\\begin{tikzcd}\n\\end{tikzcd}") == "")
  matrix = begin
    renderer.send(:compile_svg, "$\\begin{pNiceMatrix} a \\end{pNiceMatrix}$")
  rescue RuntimeError => error
    error.message
  end
  diagram && matrix == "measured"
end

puts "glyph data"
data = ExternalTikzcdRenderer.glyphs
check("every outline is a path the renderer can scale") do
  data["glyphs"].values.flat_map(&:values).all? { |outline| outline.match?(/\A(?:[MLHVCSZ](?:-?\d+(?:\.\d+)?(?: |(?=-|[A-Z]|\z)))*)+\z/) }
end
check("the metrics are whole TFM files") do
  data["tfm"].values.all? { |tfm| (bytes = tfm.unpack1("m")).unpack1("n") * 4 == bytes.bytesize }
end
check("the calligraphic capitals and the fonts of a picture's text are there") do
  (65..90).all? { |code| data["glyphs"]["newcmsy10"].key?(code.to_s) } &&
    ExternalTikzcdRenderer::TEXT_STYLES.keys.all? { |font| data["tfm"].key?(font) && data["widths"].key?(font) }
end

puts(($failures.zero? ? "\nall checks passed" : "\n#{$failures} failed"))
exit($failures.zero? ? 0 : 1)
