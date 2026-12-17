# frozen_string_literal: true

require "digest"
require "fileutils"
require "json"
require "open3"
require "rexml/document"
require "tmpdir"

module ExternalTikzcdRenderer
  CACHE_VERSION = "9"
  DEFAULT_CACHE_DIR = ".jekyll-cache/tikzcd"
  # The diagrams' 10pt math size in the SVG user unit, the big point.
  TEX_EM_BP = 10 * 72 / 72.27
  # MathJax sizes its SVG output in ex, taking the x-height of its font
  # (mathjax-newcm) to be the x-height of the surrounding text. Sizing diagrams
  # the same way makes 10pt equal MathJax's em at every font size.
  MATHJAX_X_HEIGHT = 0.442
  # New Computer Modern's own x-height is lower, so that MathJax's em is a little smaller than
  # the text's. A picture's text is the page's text and takes the text's em.
  TEXT_X_HEIGHT = 0.431
  TEXT_SCALE = format("%.5f", MATHJAX_X_HEIGHT / TEXT_X_HEIGHT)
  # New Computer Modern's outlines for the glyphs of TeX's fonts, and the symbol font's metrics
  # with its widths (scripts/diagram_glyphs.py).
  GLYPHS_PATH = File.expand_path("tikzcd_glyphs.json", __dir__)
  DISPLAY_MATH_PATTERN = /\$\$(?<body>.*?)\$\$/m
  # One diagram environment and nothing else: the body may not end another one.
  TIKZ_ENVIRONMENT_PATTERN = /\A\s*(?<environment>\\begin\s*\{(?<name>tikzcd|tikzpicture)\}(?:\[[^\]\r\n]*\])?(?:(?!\\end\s*\{\k<name>\}).)*\\end\s*\{\k<name>\})\s*\z/m
  TIKZ_BEGIN_PATTERN = /\\begin\s*\{(?:tikzcd|tikzpicture)\}/
  # The matrices and arrays of nicematrix, which MathJax cannot typeset. A formula holding one is
  # typeset by LaTeX, as one holding a diagram is, with the package loaded. The Obsidian plugin's
  # main.js looks for the same environments.
  NICEMATRIX_BEGIN_PATTERN = /\\begin\s*\{(?:[pbBvV]?Nice(?:Matrix|Array)|NiceArrayWithDelims)\}/
  # nicematrix draws its dotted lines and blocks from where the run before put the cells, which it
  # reads back from the aux file: LaTeX runs until that file stops changing, at most this often.
  LATEX_RUNS = 4
  HASSE_PATTERN = /\\begin\s*\{tikzpicture\}\s*\[[^\]]*\bhasse\b/
  # What every diagram's document adds to TikZ. A post has no preamble of its own, and the
  # `hasse` style gives a tikzpicture what tikz-cd gives its diagrams: it sits centred on the
  # math axis, here 0.25em above the baseline, so it lines up with the math around it. The
  # Obsidian plugin's main.js defines the same; test_tikzcd_renderer.rb keeps them together.
  TIKZ_PREAMBLE = <<~'LATEX'.strip
    \usetikzlibrary{positioning}
    \tikzset{
      hasse/.style={
        baseline={([yshift=-.25em]current bounding box.center)},
        dot/.style={circle, fill, inner sep=0pt, minimum size=3pt},
      },
    }
  LATEX

  # What a document with a matrix of nicematrix adds: the package, with the TikZ library its
  # \Hbrace and \Vbrace need, and what MathJax has of its own, as LaTeX sets the formula in
  # MathJax's place: mathtools and the site's macros (assets/js/mathjax-config.js). The star is
  # the book's (scripts/book/site-macros.tex) without the invisible character that makes it copy
  # as a star. The Obsidian plugin's main.js has the same; test_tikzcd_renderer.rb keeps all
  # three alike.
  NICEMATRIX_PREAMBLE = <<~'LATEX'.strip
    \usepackage{mathtools}
    \usepackage{nicematrix}
    \usetikzlibrary{decorations.pathreplacing}
    \makeatletter
    \newcommand\ext@whitestar@draw{%
      \pgfpicture
        \pgfsetlinewidth{.0436em}\pgfsetmiterjoin\pgfsetmiterlimit{4}%
        \pgfpathmoveto{\pgfpoint{.2877em}{.4720em}}%
        \pgfpathlineto{\pgfpoint{.2336em}{.3147em}}%
        \pgfpathlineto{\pgfpoint{.0653em}{.3126em}}%
        \pgfpathlineto{\pgfpoint{.2002em}{.2132em}}%
        \pgfpathlineto{\pgfpoint{.1502em}{.0545em}}%
        \pgfpathlineto{\pgfpoint{.2877em}{.1505em}}%
        \pgfpathlineto{\pgfpoint{.4252em}{.0545em}}%
        \pgfpathlineto{\pgfpoint{.3752em}{.2132em}}%
        \pgfpathlineto{\pgfpoint{.5102em}{.3126em}}%
        \pgfpathlineto{\pgfpoint{.3418em}{.3147em}}%
        \pgfpathclose
        \pgfusepath{stroke}%
        \pgfresetboundingbox
        \pgfpathrectanglecorners{\pgfpoint{.0054em}{-.0146em}}{\pgfpoint{.5700em}{.5391em}}%
        \pgfusepath{use as bounding box}%
      \endpgfpicture}
    \newcommand\ext@whitestar[1]{\vcenter{\hbox{\fontsize{#1}{#1}\selectfont\ext@whitestar@draw}}}
    \newcommand\whitestar{\mathbin{\mathchoice
      {\ext@whitestar\tf@size}{\ext@whitestar\tf@size}%
      {\ext@whitestar\sf@size}{\ext@whitestar\ssf@size}}}
    \newcommand\lowparen[1]{%
      \mathinner{\mathopen{\lower.3em\hbox{$\bigg($}}#1\mathclose{\lower.3em\hbox{$\bigg)$}}}}
    \makeatother
  LATEX

  # A picture's text has fonts of its own, TeX's under another name, so that it can be told from
  # its math and set in the size of the page's text. The math keeps the size of MathJax's.
  TEXT_FONTS = <<~LATEX.strip
    \\DeclareFontFamily{OT1}{posttext}{}
    \\DeclareFontShape{OT1}{posttext}{m}{n}{<->s*[#{TEXT_SCALE}]newcmr10}{}
    \\DeclareFontShape{OT1}{posttext}{m}{it}{<->s*[#{TEXT_SCALE}]newcmti10}{}
    \\DeclareFontShape{OT1}{posttext}{bx}{n}{<->s*[#{TEXT_SCALE}]newcmbx10}{}
    \\renewcommand\\rmdefault{posttext}
  LATEX
  TEXT_STYLES = {
    "newcmr10" => %(font-style="normal" font-weight="normal"),
    "newcmti10" => %(font-style="italic" font-weight="normal"),
    "newcmbx10" => %(font-style="normal" font-weight="bold")
  }.freeze
  # The pieces TeX builds a tall delimiter from, as around a matrix (cmex10's bars, parentheses,
  # brackets and braces). New Computer Modern's are of other lengths, so they stay Computer
  # Modern's, which are a little heavier and need no stroke to make up for their weight.
  DELIMITER_PIECES = [12, 13, *48..67].map(&:to_s).freeze
  # In bp: how near two pieces of a delimiter meet, one on the other. TeX sets them with no
  # space between, and their outlines meet within a hundredth of a bp.
  PIECES_MEET = 0.05
  # In bp: how near two corners of an outline lie to be one, or on one line.
  CORNERS_MEET = 0.0001
  GLYPH_USE = %r{\A<use x=["'](?<x>[^"']*)["'] y=["'](?<y>[^"']*)["'] (?:xlink:)?href=["']#g(?<font>\d+)-(?<char>\d+)["']/>$}
  # In thousandths of an em: more than any kern, less than any space between words.
  WORD_GAP = 160
  # Half the width of a line as PGF draws it, about, in bp: how far it reaches past its points.
  HALF_LINE = 0.2
  # An SVG matrix [a, b, c, d, e, f] takes (x, y) to (ax + cy + e, bx + dy + f).
  IDENTITY = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0].freeze
  # The characters of TeX's text fonts (OT1), but for the accents, which have no place in a <text>.
  TEXT_CHARACTERS = (33..122).to_h { |code| [code, code.chr] }.except(94, 95).merge(
    (0..10).zip("ΓΔΘΛΞΠΣΥΦΨΩ".chars).to_h,
    { 11 => "ﬀ", 12 => "ﬁ", 13 => "ﬂ", 14 => "ﬃ", 15 => "ﬄ", 16 => "ı", 17 => "ȷ", 25 => "ß", 26 => "æ", 27 => "œ",
      28 => "ø", 29 => "Æ", 30 => "Œ", 31 => "Ø", 34 => "”", 39 => "’", 60 => "¡", 62 => "¿", 92 => "“", 96 => "‘",
      123 => "–", 124 => "—" }
  ).freeze

  class RenderError < StandardError; end

  def self.glyphs
    @glyphs ||= JSON.parse(File.read(GLYPHS_PATH))
  end

  def self.glyphs_digest
    @glyphs_digest ||= Digest::SHA256.file(GLYPHS_PATH).hexdigest
  end

  class Processor
    def initialize(site, item)
      @site = site
      @item = item
      @diagram_index = 0
      @cache_dir = File.expand_path(
        site.config.dig("tikzcd", "cache_dir") || DEFAULT_CACHE_DIR,
        site.source
      )
    end

    def render(content)
      return content unless content&.include?("tikz") || content&.include?("Nice")

      lines = content.lines
      output = +""
      markdown = +""
      index = 0

      while index < lines.length
        opening = opening_fence(lines[index])

        unless opening
          markdown << lines[index]
          index += 1
          next
        end

        output << render_display_tikz(markdown)
        markdown.clear

        closing_index = find_closing_fence(lines, index + 1, opening[:fence])
        raise RenderError, "Unclosed fenced code block in #{item_path}" unless closing_index

        if opening[:language] == "tikzcd"
          source = lines[(index + 1)...closing_index].join
          output << render_diagram(tikzcd_environment(source), opening[:indentation])
        else
          output << lines[index..closing_index].join
        end

        index = closing_index + 1
      end

      output << render_display_tikz(markdown)
      output
    end

    private

    def opening_fence(line)
      match = line.match(/\A( {0,3})(`{3,}|~{3,})([^\r\n]*)\r?\n?\z/)
      return unless match

      {
        indentation: match[1],
        fence: match[2],
        language: match[3].strip.split(/\s+/, 2).first
      }
    end

    def find_closing_fence(lines, start_index, fence)
      marker = Regexp.escape(fence[0])
      closing_pattern = /\A {0,3}#{marker}{#{fence.length},}\s*\z/

      (start_index...lines.length).find do |index|
        lines[index].chomp.match?(closing_pattern)
      end
    end

    def render_display_tikz(markdown)
      markdown.gsub(DISPLAY_MATH_PATTERN) do |display_math|
        body = Regexp.last_match(:body)
        # The indentation of the line the formula opens on, as in a list item.
        indentation = Regexp.last_match.pre_match.rpartition("\n").last[/\A[ \t]*/]
        environment_match = body.match(TIKZ_ENVIRONMENT_PATTERN)

        if environment_match
          render_diagram(environment_match[:environment], indentation)
        elsif body.match?(TIKZ_BEGIN_PATTERN) || nicematrix?(body)
          render_diagram(display_formula(body), indentation)
        else
          display_math
        end
      end
    end

    # Diagrams set among other math, as in
    #   \begin{tikzcd}...\end{tikzcd} \quad \text{or} \quad \begin{tikzcd}...\end{tikzcd},
    # form one display formula, and so does a matrix of nicematrix, alone or not. Blank lines are
    # dropped: TeX would end the formula there.
    def display_formula(body)
      "$\\displaystyle\n#{body.strip.gsub(/\n\s*\n/, "\n")}\n$"
    end

    def tikzcd_environment(source)
      <<~LATEX.strip
        \\begin{tikzcd}
        #{source.rstrip}
        \\end{tikzcd}
      LATEX
    end

    # The figure keeps the indentation of the source it replaces, so a diagram in a list item
    # stays in that item. Unindented, it would end the list, and kramdown would start the
    # items after it as a new list, numbered from 1 again.
    def render_diagram(environment, indentation = "")
      @diagram_index += 1
      svg, digest = cached_svg(environment)
      svg = prepare_inline_svg(svg, digest, @diagram_index, environment)

      <<~HTML.gsub(/^(?=.)/) { indentation }

        <figure class="commutative-diagram" data-tikzcd-hash="#{digest[0, 12]}">
        #{svg}
        </figure>

      HTML
    end

    def cached_svg(environment)
      digest = Digest::SHA256.hexdigest([CACHE_VERSION, ExternalTikzcdRenderer.glyphs_digest, environment].join("\0"))
      cache_path = File.join(@cache_dir, "#{digest}.svg")

      return [File.read(cache_path), digest] if File.file?(cache_path)

      FileUtils.mkdir_p(@cache_dir)
      svg = compile_svg(environment)
      File.write(cache_path, svg)
      [svg, digest]
    end

    def compile_svg(environment)
      Dir.mktmpdir("jekyll-tikzcd-") do |directory|
        File.write(File.join(directory, "diagram.tex"), latex_document(environment))
        write_fonts(directory)

        typeset(directory, environment)
        run_command(
          ["dvisvgm", "--fontmap=+diagram.map", "--no-fonts", "--bbox=papersize", "--exact-bbox", "--output=diagram.svg", "diagram.dvi"],
          directory,
          "dvisvgm"
        )
        # Glyph paths do not record their font and its size; the font output
        # keeps them per font number, which both runs assign alike.
        run_command(
          ["dvisvgm", "--fontmap=+diagram.map", "--bbox=papersize", "--exact-bbox", "--output=fonts.svg", "diagram.dvi"],
          directory,
          "dvisvgm"
        )

        svg = draw_characters(
          File.read(File.join(directory, "diagram.svg")),
          # Only its ASCII style sheet is read; the embedded glyphs may not be UTF-8.
          File.binread(File.join(directory, "fonts.svg"))
        )
        nicematrix?(environment) ? fit_to_drawing(svg) : svg
      end
    rescue Errno::ENOENT => error
      raise RenderError,
            "#{error.message}. Install a TeX distribution providing latex and dvisvgm to render TikZ diagrams."
    end

    # One run sets a diagram. A matrix of nicematrix takes a second, which reads where the first
    # put the cells, and a third only if that moved them.
    def typeset(directory, environment)
      aux = nil
      LATEX_RUNS.times do
        run_command(
          ["latex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error", "-no-shell-escape", "diagram.tex"],
          directory,
          "LaTeX"
        )
        break unless nicematrix?(environment)

        written = File.read(File.join(directory, "diagram.aux"))
        break if written == aux

        aux = written
      end
    end

    def run_command(command, directory, label)
      stdout, stderr, status = Open3.capture3(*command, chdir: directory)
      return if status.success?

      details = [stdout, stderr].join("\n").lines.last(35).join
      raise RenderError, "#{label} failed for #{item_path}:\n#{details}"
    end

    # The metrics the document adds to TeX's own. dvisvgm needs an outline for their characters
    # too, and takes Computer Modern's until draw_glyphs puts New Computer Modern's in its place.
    def write_fonts(directory)
      fonts = ExternalTikzcdRenderer.glyphs["tfm"]
      fonts.each { |font, tfm| File.binwrite(File.join(directory, "#{font}.tfm"), tfm.unpack1("m")) }
      File.write(
        File.join(directory, "diagram.map"),
        fonts.keys.map { |font| "#{font} #{font.delete_prefix('new').upcase} <#{font.delete_prefix('new')}.pfb\n" }.join
      )
    end

    # TeX sets the diagram in Computer Modern, and every character stays where TeX put it. The
    # text becomes text again, which the page sets in its own font, New Computer Modern; the math
    # is drawn with New Computer Modern's outlines, as MathJax draws the math around it.
    def draw_characters(svg, font_svg)
      fonts = font_svg.scan(/\btext\.f(\d+)\s*\{[^}]*\bfont-family:\s*([^;}\s]+)[^}]*\bfont-size:\s*(\d+(?:\.\d+)?)px/)
                      .to_h { |number, family, size| [number, [family, size]] }

      svg = draw_glyphs(drop_unused(set_text(svg, fonts)), fonts)
      drop_unused(join_delimiters(svg, fonts))
    end

    # dvisvgm draws a character as <use x='…' y='…' xlink:href='#g<font>-<char>'/>, one to a line.
    # The characters of one font on one baseline are a run of text.
    def set_text(svg, fonts)
      svg.lines.chunk_while do |line, following|
        use, other = line.match(GLYPH_USE), following.match(GLYPH_USE)
        use && other && use[:font] == other[:font] && use[:y] == other[:y]
      end.map { |lines| text_element(lines.filter_map { |line| line.match(GLYPH_USE) }, fonts) || lines.join }.join
    end

    # A run as a <text>, with each character where TeX put it, kerns and all. TeX leaves a space
    # between words as a gap, and the words are told apart by it.
    def text_element(uses, fonts)
      family, size = fonts[uses.first[:font]] unless uses.empty?
      return unless TEXT_STYLES.key?(family) && uses.all? { |use| TEXT_CHARACTERS.key?(use[:char].to_i) }

      places = []
      text = +""
      uses.each_with_index do |use, index|
        if index.positive? && word_gap?(uses[index - 1], use, family, size.to_f)
          places << use[:x]
          text << " "
        end
        places << use[:x]
        text << TEXT_CHARACTERS[use[:char].to_i]
      end

      text = text.gsub(/[&<>]/, "&" => "&amp;", "<" => "&lt;", ">" => "&gt;")
      %(<text x="#{places.join(' ')}" y="#{uses.first[:y]}" font-size="#{size}" #{TEXT_STYLES[family]} fill="currentColor">#{text}</text>\n)
    end

    def word_gap?(use, following, family, size)
      width = ExternalTikzcdRenderer.glyphs["widths"][family][use[:char]]
      following[:x].to_f - use[:x].to_f > (width + WORD_GAP) * size / 1000
    end

    # The glyphs of what is text now are drawn no more.
    def drop_unused(svg)
      loop do
        used = svg.scan(/\bhref=["']#(g\d+-\d+)["']/).flatten
        smaller = svg.gsub(%r{^<(?:path|use) id=["'](g\d+-\d+)["'][^>]*/>\n}) { |tag| used.include?(Regexp.last_match(1)) ? tag : "" }
        return svg if smaller == svg

        svg = smaller
      end
    end

    # dvisvgm defines each glyph once, as <path id="g<font>-<char>"> at that
    # font's size, and draws other sizes of the same font through a scaled
    # <use>. Multiplying the path's stroke by its font size lets post.css give
    # the stroke per em, and the <use> scaling carries it to every size, as
    # MathJax's own glyph strokes scale with its script sizes. A glyph without
    # an outline in New Computer Modern (scripts/diagram_glyphs.py) stays
    # Computer Modern's, with the stroke that makes up for its weight, unless
    # it is a piece of a tall delimiter.
    def draw_glyphs(svg, fonts)
      outlines = ExternalTikzcdRenderer.glyphs["glyphs"]

      svg.gsub(/<path id=(["'])g(\d+)-(\d+)\1\s+d=(["'])([^"']*)\4/) do
        quote, font, char, outline = Regexp.last_match.values_at(1, 2, 3, 5)
        raise RenderError, "dvisvgm did not report the size of font #{font} for #{item_path}" unless fonts.key?(font)

        family, size = fonts[font]
        own = outlines.dig(family, char) || outlines.dig(family.delete_prefix("new"), char)
        outline = scale_outline(own, size.to_f / 1000) if own
        as_heavy = own || delimiter_piece?(family, char)
        stroke = as_heavy ? "--tikzcd-glyph-stroke" : "--tikzcd-cm-glyph-stroke"
        %(<path id=#{quote}g#{font}-#{char}#{quote} #{stroke_style(stroke, size)} d=#{quote}#{outline}#{quote})
      end
    end

    def stroke_style(stroke, size)
      %(style="stroke-width:calc(var(#{stroke}, 0px) * #{size})")
    end

    def delimiter_piece?(family, char)
      family == "cmex10" && DELIMITER_PIECES.include?(char)
    end

    def scale_outline(outline, factor)
      outline.gsub(/-?\d+(?:\.\d+)?/) { |number| format_number(number.to_f * factor) }
    end

    # TeX builds a tall delimiter, as around a matrix, from pieces set one under another: a
    # bracket from its top and its bottom, with as many lengths of bar between them as it needs.
    # A length of a bracket's bar is a plain rectangle, and Safari on an iPad draws a rectangle
    # wider than it is, its sides rounded out to whole pixels, alone or as one part of a path:
    # the middle of the bracket looked darker than its ends. The pieces of a delimiter, one under
    # another at one place, are drawn as one path, filled and stroked as one shape, with the
    # stroke of its pieces, and a bracket's as one polygon, with no rectangle in it
    # (delimiter_outline).
    def join_delimiters(svg, fonts)
      outlines = glyph_outlines(svg)
      joined = {}

      svg = svg.lines.chunk_while do |line, following|
        piece, other = placed_piece(line, fonts), placed_piece(following, fonts)
        piece && other && piece[:font] == other[:font] && piece[:x] == other[:x]
      end.map do |lines|
        pieces = lines.map { |line| placed_piece(line, fonts) }
        next lines.join if pieces.size < 2 || pieces.any? { |piece| !outlines.key?(piece[:id]) }

        first = pieces.first
        outline = delimiter_outline(pieces.map do |piece|
          path, scale = outlines[piece[:id]]
          placed_outline(path, scale, piece[:y].to_f - first[:y].to_f)
        end)
        id = joined[[outline, fonts[first[:font]][1]]] ||= "delimiter#{joined.size + 1}"
        "<use x='#{first[:x]}' y='#{first[:y]}' xlink:href='##{id}'/>\n"
      end.join

      paths = joined.map do |(outline, size), id|
        "<path id='#{id}' #{stroke_style('--tikzcd-glyph-stroke', size)} d='#{outline}'/>\n"
      end
      svg.sub("</defs>") { "#{paths.join}</defs>" }
    end

    def placed_piece(line, fonts)
      use = line.match(GLYPH_USE)
      return unless use && delimiter_piece?(fonts.dig(use[:font], 0), use[:char])

      { id: "g#{use[:font]}-#{use[:char]}", font: use[:font], x: use[:x], y: use[:y] }
    end

    # Each glyph's outline, and the scale it is drawn at: dvisvgm draws a font at another size
    # through a scaled <use> of its glyphs.
    def glyph_outlines(svg)
      outlines = svg.scan(/<path id=(["'])(g\d+-\d+)\1[^>]*?\sd=(["'])([^"']*)\3/)
                    .to_h { |_, id, _, outline| [id, [outline, 1.0]] }
      svg.scan(/<use id=(["'])(g\d+-\d+)\1 (?:xlink:)?href=(["'])#(g\d+-\d+)\3 transform=(["'])scale\(([\d.]+)\)\5/)
         .each { |_, id, _, glyph, _, scale| outlines[id] = [outlines[glyph][0], scale.to_f] if outlines.key?(glyph) }
      outlines
    end

    # An outline at `scale` times its size, `shift` lower down. dvisvgm writes absolute commands:
    # the numbers of an H are x, those of a V are y, and the others' come in pairs of x and y.
    def placed_outline(outline, scale, shift)
      outline.gsub(/([A-Za-z])([^A-Za-z]*)/) do
        command = Regexp.last_match(1)
        numbers = Regexp.last_match(2).scan(/-?\d*\.?\d+/).each_with_index.map do |number, index|
          y = command == "V" || (command != "H" && index.odd?)
          format_number(number.to_f * scale + (y ? shift : 0))
        end
        command + numbers.join(" ")
      end
    end

    # The outlines of a delimiter's pieces, top to bottom, as one outline. A bracket's pieces are
    # polygons cut straight across its bar where one meets the next, and each is joined to the
    # one above it along that cut, so that the bracket is one polygon. A piece with curves keeps
    # its outline as a part of the path: a parenthesis's, a brace's and a bar's, whose corners
    # are rounded, no rectangle among them.
    def delimiter_outline(outlines)
      parts = outlines.each_with_object([]) do |outline, joined|
        polygon = polygon_of(outline)
        both = polygon && joined.last.is_a?(Array) && joined_polygon(joined.last, polygon)

        if both
          joined[-1] = both
        else
          joined << (polygon || outline)
        end
      end
      parts.map { |part| part.is_a?(Array) ? polygon_outline(part) : part }.join
    end

    # The corners, in order, of an outline drawn with straight lines alone, one M, then H, V and
    # L, closed; nil for any other outline.
    def polygon_of(outline)
      return unless outline.match?(/\AM[^A-Za-z]+(?:[HVL][^A-Za-z]+)+Z\z/)

      corners = []
      outline.scan(/([MHVL])([^A-Za-z]+)/) do |command, values|
        numbers = values.scan(/-?\d*\.?\d+/).map(&:to_f)
        x, y = corners.last

        case command
        when "H" then numbers.each { |value| corners << [value, y] }
        when "V" then numbers.each { |value| corners << [x, value] }
        else
          return if numbers.empty? || numbers.size.odd?

          corners.concat(numbers.each_slice(2).to_a)
        end
      end
      corners.pop if same_corner?(corners.first, corners.last)
      corners if corners.size >= 3
    end

    # Two polygons, the one on the other, as one: joined where the lower one's top is cut
    # straight across what the upper one's bottom is, and the two meet there; nil if they do not.
    def joined_polygon(upper, lower)
      bottom = level_edge(upper, upper.map(&:last).max)
      top = level_edge(lower, lower.map(&:last).min)
      return unless bottom && top

      left, right = upper[bottom], upper[(bottom + 1) % upper.size]
      over, under = lower[top], lower[(top + 1) % lower.size]
      return unless near?(over[0], right[0]) && near?(under[0], left[0]) && (over[1] - left[1]).abs <= PIECES_MEET

      simplified((1..upper.size).map { |step| upper[(bottom + step) % upper.size] } +
                 (1..lower.size).map { |step| lower[(top + step) % lower.size] })
    end

    # The one edge of a polygon that runs straight across at y, by the index of its first corner.
    def level_edge(corners, y)
      edges = corners.each_index.select do |index|
        here, there = corners[index], corners[(index + 1) % corners.size]
        near?(here[1], y) && near?(there[1], y) && !near?(here[0], there[0])
      end
      edges.first if edges.size == 1
    end

    # A polygon without the corners its pieces left where they met: one on the line through its
    # neighbours, across or up and down, or one where the corner before it is.
    def simplified(corners)
      corners = corners.dup
      loop do
        index = corners.each_index.find do |at|
          before, here, after = corners[at - 1], corners[at], corners[(at + 1) % corners.size]
          same_corner?(before, here) || (near?(before[0], here[0]) && near?(here[0], after[0])) ||
            (near?(before[1], here[1]) && near?(here[1], after[1]))
        end
        return corners unless index && corners.size > 3

        corners.delete_at(index)
      end
    end

    # A polygon as dvisvgm writes an outline: from its first corner around to it again.
    def polygon_outline(corners)
      steps = corners.rotate.each_with_index.map do |corner, index|
        previous = corners[index]
        if near?(corner[1], previous[1])
          "H#{format_number(corner[0])}"
        elsif near?(corner[0], previous[0])
          "V#{format_number(corner[1])}"
        else
          "L#{format_number(corner[0])} #{format_number(corner[1])}"
        end
      end
      "M#{format_number(corners[0][0])} #{format_number(corners[0][1])}#{steps.join}Z"
    end

    def same_corner?(one, other)
      near?(one[0], other[0]) && near?(one[1], other[1])
    end

    def near?(value, other)
      (value - other).abs <= CORNERS_MEET
    end

    # nicematrix leaves no room for what it draws outside a matrix, such as \OverBrace, and an SVG
    # shows nothing outside its box. The formula's box grows to take in all that is drawn.
    def fit_to_drawing(svg)
      root = REXML::Document.new(svg).root
      left, top, width, height = root.attributes["viewBox"].split.map(&:to_f)
      definitions = REXML::XPath.match(root, "//defs/*").to_h { |element| [element.attributes["id"], element] }
      points = drawn_points(root, IDENTITY, definitions)
      return svg if points.empty?

      xs, ys = points.transpose
      x0, y0 = [left, *xs].min, [top, *ys].min
      x1, y1 = [left + width, *xs].max, [top + height, *ys].max
      box = [x0, y0, x1 - x0, y1 - y0].map { |value| format_number(value) }
      svg.sub(/<svg\b[^>]*>/) do |tag|
        tag.sub(/\bwidth=(["'])[^"']*\1/, "width='#{box[2]}pt'")
           .sub(/\bheight=(["'])[^"']*\1/, "height='#{box[3]}pt'")
           .sub(/\bviewBox=(["'])[^"']*\1/, "viewBox='#{box.join(' ')}'")
      end
    end

    # The points an element's outlines run through (and their control points), on the page; a line
    # reaches past its own by half its width. A glyph's outline has an id.
    def drawn_points(element, matrix, definitions)
      matrix = transformed(matrix, element.attributes["transform"])
      case element.name
      when "defs" then []
      when "svg", "g" then element.elements.flat_map { |child| drawn_points(child, matrix, definitions) }
      when "use"
        target = definitions[(element.attributes["xlink:href"] || element.attributes["href"]).to_s.delete_prefix("#")]
        return [] unless target

        place = [1.0, 0.0, 0.0, 1.0, element.attributes["x"].to_f, element.attributes["y"].to_f]
        drawn_points(target, times(matrix, place), definitions)
      when "rect"
        x, y, width, height = %w[x y width height].map { |name| element.attributes[name].to_f }
        [[x, y], [x + width, y], [x, y + height], [x + width, y + height]].map { |point| placed(matrix, point) }
      when "path"
        line = element.attributes["id"].nil? && element.attributes["stroke"] != "none"
        points = path_points(element.attributes["d"].to_s)
        points = points.flat_map { |x, y| [[x - HALF_LINE, y - HALF_LINE], [x + HALF_LINE, y + HALF_LINE]] } if line
        points.map { |point| placed(matrix, point) }
      else []
      end
    end

    # dvisvgm and PGF write paths with absolute coordinates.
    def path_points(path)
      at = [0.0, 0.0]
      path.scan(/([MLHVCSQT])([^A-Za-z]*)/).flat_map do |command, rest|
        numbers = rest.scan(/-?\d*\.?\d+/).map(&:to_f)
        points = case command
                 when "H" then numbers.map { |x| at = [x, at[1]] }
                 when "V" then numbers.map { |y| at = [at[0], y] }
                 else numbers.each_slice(2).to_a
                 end
        at = points.last if points.any?
        points
      end
    end

    def transformed(matrix, transform)
      transform.to_s.scan(/(matrix|translate|scale)\s*\(([^)]*)\)/).reduce(matrix) do |result, (kind, values)|
        a, b, c, d, e, f = values.split(/[\s,]+/).map(&:to_f)
        times(result, case kind
                      when "matrix" then [a, b, c, d, e, f]
                      when "translate" then [1.0, 0.0, 0.0, 1.0, a, b || 0.0]
                      else [a, 0.0, 0.0, b || a, 0.0, 0.0]
                      end)
      end
    end

    def times(one, other)
      a, b, c, d, e, f = one
      p, q, r, s, t, u = other
      [a * p + c * q, b * p + d * q, a * r + c * s, b * r + d * s, a * t + c * u + e, b * t + d * u + f]
    end

    def placed(matrix, point)
      a, b, c, d, e, f = matrix
      [a * point[0] + c * point[1] + e, b * point[0] + d * point[1] + f]
    end

    # MathJax draws sub- and superscripts by scaling its 10pt glyphs by 0.707,
    # where TeX switches to the heavier optical sizes (cmmi7, cmmi5, ...). Use
    # the 10pt designs at every size and MathJax's script sizes so that labels
    # match the surrounding math.
    #
    # A lone diagram is typeset as its own tikzpicture. A display formula has to
    # stay on one page, which the tikz option (a page per tikzpicture) would
    # prevent. A picture's box leaves out half of a line along its edge, a
    # frame's, so a picture has a border of half TikZ's line width.
    #
    # Only a document with a matrix of nicematrix loads the package and what
    # goes with it, so that no diagram's document changes.
    def latex_document(environment)
      diagram = environment[TIKZ_ENVIRONMENT_PATTERN, :name]
      <<~LATEX
        \\def\\pgfsysdriver{pgfsys-dvisvgm.def}
        \\documentclass[#{"tikz," if diagram}border=#{diagram == "tikzpicture" ? "0.2pt" : "0pt"}]{standalone}
        \\DeclareFontShape{OT1}{cmr}{m}{n}{<->cmr10}{}
        \\DeclareFontShape{OT1}{cmr}{m}{it}{<->cmti10}{}
        \\DeclareFontShape{OT1}{cmr}{bx}{n}{<->cmbx10}{}
        \\DeclareFontShape{OML}{cmm}{m}{it}{<->cmmi10}{}
        \\DeclareFontShape{OML}{cmm}{b}{it}{<->cmmib10}{}
        \\DeclareFontShape{OMS}{cmsy}{m}{n}{<->newcmsy10}{}
        \\DeclareFontShape{OMS}{cmsy}{b}{n}{<->cmbsy10}{}
        \\DeclareFontShape{OMX}{cmex}{m}{n}{<->cmex10}{}
        \\DeclareFontFamily{U}{msa}{}
        \\DeclareFontShape{U}{msa}{m}{n}{<->msam10}{}
        \\DeclareFontFamily{U}{msb}{}
        \\DeclareFontShape{U}{msb}{m}{n}{<->msbm10}{}
        \\DeclareMathSizes{10}{10}{7.07}{5}
        #{TEXT_FONTS if diagram == "tikzpicture"}
        \\usepackage{amsmath,amssymb}
        \\usepackage{tikz-cd}
        #{TIKZ_PREAMBLE}
        #{NICEMATRIX_PREAMBLE if nicematrix?(environment)}
        \\makeatletter
        \\def\\pgfsys@papersize#1#2{}
        \\let\\tikzcd@typesetpicturebox\\pgfsys@typesetpicturebox
        \\def\\pgfsys@typesetpicturebox#1{%
          \\pgf@sys@svg@inpicturetrue
          \\tikzcd@typesetpicturebox#1%
        }
        \\makeatother
        \\begin{document}
        #{environment}
        \\end{document}
      LATEX
    end

    def nicematrix?(environment)
      environment.match?(NICEMATRIX_BEGIN_PATTERN)
    end

    # A formula with a matrix of nicematrix and no diagram is math, as MathJax's is. post.css gives
    # its rules and dots the colour of the text.
    def matrix?(environment)
      nicematrix?(environment) && !environment.match?(TIKZ_BEGIN_PATTERN)
    end

    def diagram_name(environment)
      return "Hasse diagram" if environment.match?(HASSE_PATTERN)
      return "Commutative diagram" if environment.include?("{tikzcd}")

      matrix?(environment) ? "Matrix" : "Diagram"
    end

    # The name, for screen readers and the narration, is an aria-label: a browser shows the
    # text of a <title> in a tooltip over the diagram.
    def prepare_inline_svg(svg, digest, index, environment)
      svg = svg.sub(/\A\s*<\?xml[^>]*>\s*/m, "")
      svg = svg.sub(/\A\s*<!DOCTYPE.*?>\s*/m, "")

      svg = namespace_svg_ids(svg, "tikzcd-#{digest[0, 10]}-#{index}-")

      svg.sub(/<svg\b([^>]*)>/m) do
        attributes = normalize_svg_dimensions(Regexp.last_match(1))

        classes = "commutative-diagram__svg#{' commutative-diagram__svg--matrix' if matrix?(environment)}"
        %(<svg class="#{classes}" role="img" aria-label="#{diagram_name(environment)}"#{attributes}>#{selection_box(attributes)})
      end.strip
    end

    # A box as big as the picture, which draws nothing: where the system draws a selection, as
    # on an iPad, it is what is highlighted of the diagram, the diagram's glyphs and lines left
    # out of the selection (post.css). Each of them would be highlighted as a box of its own.
    def selection_box(attributes)
      view = attributes[/\bviewBox=(["'])([^"']*)\1/, 2].to_s.split(/[\s,]+/)
      return "" unless view.size == 4 && view.all? { |value| value.match?(/\A-?\d*\.?\d+\z/) }

      x, y, width, height = view
      %(\n<rect class="selection-box" x="#{x}" y="#{y}" width="#{width}" height="#{height}" fill="none"/>)
    end

    # dvisvgm gives the page size in pt, meaning big points.
    def normalize_svg_dimensions(attributes)
      attributes.gsub(/\b(?<name>width|height)=(?<quote>["'])(?<value>\d+(?:\.\d+)?)pt\k<quote>/) do
        name = Regexp.last_match(:name)
        quote = Regexp.last_match(:quote)
        ex_value = Regexp.last_match(:value).to_f / TEX_EM_BP / MATHJAX_X_HEIGHT

        "#{name}=#{quote}#{format_number(ex_value)}ex#{quote}"
      end
    end

    def format_number(value)
      format("%.6f", value)
        .sub(/0+\z/, "")
        .sub(/\.\z/, "")
    end

    def namespace_svg_ids(svg, prefix)
      ids = svg.scan(/\bid=(["'])([^"']+)\1/).map { |match| match[1] }.uniq

      ids.each do |id|
        namespaced_id = "#{prefix}#{id}"
        svg = svg.gsub(/\bid=(["'])#{Regexp.escape(id)}\1/, %(id="#{namespaced_id}"))
        svg = svg.gsub(/(["'])##{Regexp.escape(id)}\1/, %("##{namespaced_id}"))
        svg = svg.gsub(/url\(##{Regexp.escape(id)}\)/, "url(##{namespaced_id})")
      end

      svg
    end

    def item_path
      if @item.respond_to?(:relative_path)
        @item.relative_path
      elsif @item.respond_to?(:path)
        @item.path
      else
        "Markdown document"
      end
    end
  end

  module_function

  def enabled?(site)
    (site.config["tikzcd"] || {})["enabled"] != false
  end

  def markdown_item?(item)
    path = item.respond_to?(:relative_path) ? item.relative_path : item.path
    [".md", ".markdown"].include?(File.extname(path.to_s).downcase)
  end
end

if defined?(Jekyll)
  Jekyll::Hooks.register [:pages, :documents], :pre_render do |item|
    site = item.respond_to?(:site) ? item.site : nil
    next unless site
    next unless ExternalTikzcdRenderer.enabled?(site)
    next unless ExternalTikzcdRenderer.markdown_item?(item)

    item.content = ExternalTikzcdRenderer::Processor.new(site, item).render(item.content)
  rescue ExternalTikzcdRenderer::RenderError => error
    raise Jekyll::Errors::FatalException, "TikZ rendering failed: #{error.message}"
  end
end
