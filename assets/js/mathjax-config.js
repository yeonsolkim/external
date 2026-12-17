(function () {
  function promoteListItemDisplayMath() {
    var elements = document.querySelectorAll('.post-body li > p, .post-body li');
    var trailingDisplayCandidate = /(?:\s*<br\s*\/?>\s*|\s*\n\s*)\\\(([\s\S]*?)\\\)\s*$/i;

    elements.forEach(function (element) {
      if (element.closest('pre, code, script, style, textarea, noscript, mjx-container')) {
        return;
      }

      var html = element.innerHTML;

      if (html.indexOf('\\(') === -1 || !trailingDisplayCandidate.test(html)) {
        return;
      }

      element.innerHTML = html.replace(
        trailingDisplayCandidate,
        function (_match, math) {
          return '\n\\[' + math.trim() + '\\]';
        }
      );
    });
  }

  function markListItemsWithDisplayMath() {
    var listItems = document.querySelectorAll('.post-body li');

    listItems.forEach(function (listItem) {
      if (listItem.closest('pre, code, script, style, textarea, noscript, mjx-container')) {
        return;
      }

      if (listItem.innerHTML.indexOf('\\[') !== -1) {
        listItem.classList.add('list-item-display-math');

        var content = listItem.innerHTML.trim()
          .replace(/^<p>\s*/i, '')
          .replace(/\s*<\/p>$/i, '')
          .trim();

        if (/^\\\[[\s\S]*\\\]$/.test(content)) {
          listItem.classList.add('list-item-display-math-only');
        }
      }
    });
  }

  // The element whose ::before draws an item's label: the item itself, or the <p> a loose
  // item opens with (post.css hangs the label from that paragraph).
  function labelHost(listItem) {
    var first = listItem.firstElementChild;

    return first && first.tagName === 'P' ? first : listItem;
  }

  // post.css makes each list's label box as wide as its widest label.
  function measureLabelWidth(list, listItems, labelText) {
    if (listItems.length === 0) {
      list.style.removeProperty('--list-labelwidth');
      return;
    }

    var labelStyle = window.getComputedStyle(labelHost(listItems[0]), '::before');
    var measurer = document.createElement('span');
    measurer.style.position = 'absolute';
    measurer.style.visibility = 'hidden';
    measurer.style.whiteSpace = 'nowrap';
    measurer.style.fontFamily = labelStyle.fontFamily;
    measurer.style.fontSize = labelStyle.fontSize;
    measurer.style.fontStyle = labelStyle.fontStyle;
    measurer.style.fontWeight = labelStyle.fontWeight;
    measurer.style.letterSpacing = labelStyle.letterSpacing;
    document.body.appendChild(measurer);

    var maxWidth = 0;
    listItems.forEach(function (listItem) {
      measurer.textContent = labelText(listItem);
      maxWidth = Math.max(maxWidth, measurer.getBoundingClientRect().width);
    });

    document.body.removeChild(measurer);
    list.style.setProperty('--list-labelwidth', Math.ceil(maxWidth) + 'px');
  }

  function applyOrderedListMarkerPrefixes() {
    var orderedLists = document.querySelectorAll('.post-body ol');

    function readMarkerStyle(orderedList) {
      var markerStyle = orderedList.getAttribute('data-marker-style') ||
        orderedList.getAttribute('marker-style') ||
        '';

      markerStyle = markerStyle.trim().toLowerCase();

      if (markerStyle) {
        return markerStyle;
      }

      if (orderedList.classList.contains('reference') || orderedList.hasAttribute('reference')) {
        return 'reference';
      }

      // kramdown's footnote list; post.css sets the bare number as a superscript.
      if (orderedList.parentElement && orderedList.parentElement.classList.contains('footnotes')) {
        return 'footnote';
      }

      return '';
    }

    // enumerate's counters by depth, as \theenumi–\theenumiv print them: \arabic, \alph,
    // \roman, \Alph. Only ordered lists count; an ul in between does not.
    function enumerateDepth(orderedList) {
      var depth = 0;
      var element;

      for (element = orderedList; element && !element.classList.contains('post-body'); element = element.parentElement) {
        if (element.tagName === 'OL') {
          depth += 1;
        }
      }

      return depth;
    }

    function alphabetic(number) {
      var text = '';

      while (number > 0) {
        text = String.fromCharCode(97 + (number - 1) % 26) + text;
        number = Math.floor((number - 1) / 26);
      }

      return text;
    }

    function roman(number) {
      var numerals = [
        [1000, 'm'], [900, 'cm'], [500, 'd'], [400, 'cd'], [100, 'c'], [90, 'xc'],
        [50, 'l'], [40, 'xl'], [10, 'x'], [9, 'ix'], [5, 'v'], [4, 'iv'], [1, 'i']
      ];
      var text = '';

      numerals.forEach(function (numeral) {
        while (number >= numeral[0]) {
          text += numeral[1];
          number -= numeral[0];
        }
      });

      return text;
    }

    function formatCounter(number, depth) {
      if (number < 1) {
        return String(number);
      }

      switch ((depth - 1) % 4) {
        case 1: return alphabetic(number);
        case 2: return roman(number);
        case 3: return alphabetic(number).toUpperCase();
        default: return String(number);
      }
    }

    function formatMarkerText(markerStyle, markerText) {
      if (markerStyle === 'reference') {
        return '[' + markerText + ']';
      }

      if (markerStyle === 'footnote') {
        return markerText;
      }

      return '(' + markerText + ')';
    }

    orderedLists.forEach(function (orderedList) {
      var prefix = orderedList.getAttribute('data-marker-prefix') ||
        orderedList.getAttribute('marker-prefix') ||
        '';
      var markerStyle = readMarkerStyle(orderedList);
      // Bibliography and footnote numbers stay arabic wherever they sit.
      var depth = markerStyle ? 1 : enumerateDepth(orderedList);
      var reversed = orderedList.hasAttribute('reversed');
      var start = parseInt(
        orderedList.getAttribute('start') ||
          orderedList.getAttribute('data-start') ||
          orderedList.getAttribute(':start'),
        10
      );
      var listItems = Array.prototype.filter.call(orderedList.children, function (child) {
        return child.tagName === 'LI';
      });
      var number = Number.isNaN(start) ? (reversed ? listItems.length : 1) : start;
      prefix = prefix.trim();

      listItems.forEach(function (listItem) {
        var itemNumber = parseInt(listItem.getAttribute('value'), 10);

        if (!Number.isNaN(itemNumber)) {
          number = itemNumber;
        }

        if (prefix) {
          listItem.setAttribute('data-marker-prefix', prefix);
        } else {
          listItem.removeAttribute('data-marker-prefix');
        }

        var markerText = formatMarkerText(markerStyle, (prefix || '') + formatCounter(number, depth));
        var firstParagraph = listItem.firstElementChild;

        listItem.setAttribute('data-marker-text', markerText);

        // A loose item opens with a block <p>; post.css hangs the marker from
        // that paragraph so it shares the paragraph's first line.
        if (firstParagraph && firstParagraph.tagName === 'P') {
          firstParagraph.setAttribute('data-marker-text', markerText);
        }

        number += reversed ? -1 : 1;
      });

      measureLabelWidth(orderedList, listItems, function (listItem) {
        return listItem.getAttribute('data-marker-text') || '';
      });
    });
  }

  // Itemize labels come from post.css (\labelitemi–iv by depth); measure them as above.
  function measureItemizeLabels() {
    document.querySelectorAll('.post-body ul').forEach(function (list) {
      var listItems = Array.prototype.filter.call(list.children, function (child) {
        return child.tagName === 'LI';
      });

      measureLabelWidth(list, listItems, function (listItem) {
        var content = window.getComputedStyle(labelHost(listItem), '::before').content;

        return content.charAt(0) === '"' ? content.slice(1, -1) : '';
      });
    });
  }

  function prepareMathDelimiters() {
    promoteListItemDisplayMath();
    markListItemsWithDisplayMath();
    applyOrderedListMarkerPrefixes();
    measureItemizeLabels();
    normalizeInlineMathDelimiters();
  }

  function normalizeInlineMathDelimiters() {
    function isEscaped(text, index) {
      var backslashes = 0;
      index -= 1;

      while (index >= 0 && text[index] === '\\') {
        backslashes += 1;
        index -= 1;
      }

      return backslashes % 2 === 1;
    }

    function findInlineMathRanges(text) {
      var ranges = [];
      var start = -1;

      for (var index = 0; index < text.length; index += 1) {
        if (text[index] !== '$' || isEscaped(text, index)) {
          continue;
        }

        if (text[index + 1] === '$' || text[index - 1] === '$') {
          continue;
        }

        if (start === -1) {
          start = index;
        } else {
          ranges.push({ start: start, end: index });
          start = -1;
        }
      }

      return ranges;
    }

    function getAttributeValue(rawTag, attributeName) {
      var pattern = new RegExp("\\s" + attributeName + "\\s*=\\s*(\"([^\"]*)\"|'([^']*)'|([^\\s>]+))", 'i');
      var match = rawTag.match(pattern);

      if (!match) {
        return '';
      }

      return match[2] || match[3] || match[4] || '';
    }

    function tokenizeHtml(html) {
      var tokens = [];
      var pattern = /<a\b[^>]*>[\s\S]*?<\/a>|<\/?em\b[^>]*>/gi;
      var lastIndex = 0;
      var match;

      while ((match = pattern.exec(html))) {
        var raw = match[0];
        var synthetic = '_';

        if (match.index > lastIndex) {
          tokens.push({
            raw: html.slice(lastIndex, match.index),
            synthetic: html.slice(lastIndex, match.index),
            rawStart: lastIndex,
            rawEnd: match.index
          });
        }

        if (/^<a\b/i.test(raw)) {
          synthetic = raw.replace(
            /^<a\b[^>]*>([\s\S]*?)<\/a>$/i,
            function (_anchor, label) {
              return '[' + label + '](' + getAttributeValue(raw, 'href') + ')';
            }
          );
        }

        tokens.push({
          raw: raw,
          synthetic: synthetic,
          rawStart: match.index,
          rawEnd: pattern.lastIndex
        });

        lastIndex = pattern.lastIndex;
      }

      if (lastIndex < html.length) {
        tokens.push({
          raw: html.slice(lastIndex),
          synthetic: html.slice(lastIndex),
          rawStart: lastIndex,
          rawEnd: html.length
        });
      }

      return tokens;
    }

    function buildSyntheticMap(tokens) {
      var synthetic = '';
      var map = [];

      tokens.forEach(function (token) {
        for (var index = 0; index < token.synthetic.length; index += 1) {
          synthetic += token.synthetic[index];
          map.push({
            rawStart: token.rawStart + (token.raw === token.synthetic ? index : 0),
            rawEnd: token.raw === token.synthetic ? token.rawStart + index + 1 : token.rawEnd
          });
        }
      });

      return {
        synthetic: synthetic,
        map: map
      };
    }

    function normalizeHtml(html) {
      var tokens = tokenizeHtml(html);
      var mapped = buildSyntheticMap(tokens);
      var ranges = findInlineMathRanges(mapped.synthetic);

      if (ranges.length === 0) {
        return html;
      }

      ranges.slice().reverse().forEach(function (range) {
        var rawStart = mapped.map[range.start].rawStart;
        var rawEnd = mapped.map[range.end].rawEnd;
        var replacement = '\\(' + mapped.synthetic.slice(range.start + 1, range.end) + '\\)';
        html = html.slice(0, rawStart) + replacement + html.slice(rawEnd);
      });

      return html;
    }

    var elements = document.querySelectorAll('.post-body p, .post-body li, .post-body th, .post-body td');

    elements.forEach(function (element) {
      if (element.closest('pre, code, script, style, textarea, noscript, mjx-container')) {
        return;
      }

      if (element.innerHTML.indexOf('$') === -1) {
        return;
      }

      element.innerHTML = normalizeHtml(element.innerHTML);
    });
  }

  // MathJax measures \whitestar's <text> as it sets it, so its face has to be in by then;
  // otherwise the star would be spaced by whatever face the browser had in its place. A
  // face that fails to load leaves the reader's own star, as before.
  function loadWhiteStar() {
    if (!document.fonts || typeof document.fonts.load !== 'function') {
      return Promise.resolve();
    }

    return document.fonts.load('1em "White Star"', '☆').catch(function () {});
  }

  function normalizeInlineMathWhenReady() {
    if (document.readyState === 'loading') {
      return new Promise(function (resolve) {
        document.addEventListener('DOMContentLoaded', function () {
          prepareMathDelimiters();
          resolve();
        }, { once: true });
      });
    }

    prepareMathDelimiters();
    return Promise.resolve();
  }

  function isIOSTouchDevice() {
    var userAgent = navigator.userAgent || '';
    var platform = navigator.platform || '';

    return /iPad|iPhone|iPod/.test(userAgent) ||
      (platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  }

  function isIPhoneDevice() {
    return /iPhone|iPod/.test(navigator.userAgent || '');
  }

  function shouldScrollDisplayMath() {
    if (typeof window.matchMedia !== 'function') {
      return isIOSTouchDevice();
    }

    return isIOSTouchDevice() ||
      window.matchMedia('(max-width: 768px)').matches ||
      window.matchMedia('(pointer: coarse)').matches;
  }

  function shouldUseTouchMathWeight() {
    if (typeof window.matchMedia !== 'function') {
      return isIOSTouchDevice();
    }

    return isIOSTouchDevice() ||
      window.matchMedia('(max-width: 768px)').matches ||
      window.matchMedia('(pointer: coarse)').matches;
  }

  function prefersDarkColors() {
    return typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-color-scheme: dark)').matches;
  }

  var displayMathOverflowFrame = 0;

  // watchScrollFade comes from _includes/scroll-fade.html: an overflowing block fades out on a
  // side with content scrolled out of view, as the breadcrumb does.
  function setScrollFade(element, isOverflowing) {
    if (!isOverflowing) {
      element.classList.remove('scroll-fade');
      element.removeAttribute('data-clipped');
      element.removeAttribute('data-overlay-scrollbar');
    } else if (typeof window.watchScrollFade === 'function') {
      window.watchScrollFade(element);
    }
  }

  function updateDisplayMathOverflow() {
    displayMathOverflowFrame = 0;

    var elements = document.querySelectorAll(
      '.post-body mjx-container[display="true"], .post-body .MathJax_Display'
    );

    elements.forEach(function (element) {
      var isOverflowing = element.scrollWidth - element.clientWidth > 1;

      if (isOverflowing) {
        element.classList.add('math-overflowing');
      } else {
        element.classList.remove('math-overflowing');
      }

      setScrollFade(element, isOverflowing);
    });

    // A commutative diagram scrolls whenever it is too wide (post.css); it fades the same way.
    document.querySelectorAll('.post-body .commutative-diagram').forEach(function (diagram) {
      setScrollFade(diagram, diagram.scrollWidth - diagram.clientWidth > 1);
    });
  }

  function scheduleDisplayMathOverflowCheck() {
    if (displayMathOverflowFrame) {
      return;
    }

    displayMathOverflowFrame = window.requestAnimationFrame(updateDisplayMathOverflow);
  }

  window.normalizeInlineMathDelimiters = normalizeInlineMathDelimiters;
  window.promoteListItemDisplayMath = promoteListItemDisplayMath;
  window.markListItemsWithDisplayMath = markListItemsWithDisplayMath;
  window.applyOrderedListMarkerPrefixes = applyOrderedListMarkerPrefixes;
  window.measureItemizeLabels = measureItemizeLabels;
  window.prepareMathDelimiters = prepareMathDelimiters;
  window.updateDisplayMathOverflow = updateDisplayMathOverflow;
  normalizeInlineMathWhenReady();

  window.addEventListener('resize', scheduleDisplayMathOverflowCheck);
  window.addEventListener('orientationchange', scheduleDisplayMathOverflowCheck);

  var iOSTouchDevice = isIOSTouchDevice();
  var iPhoneDevice = isIPhoneDevice();
  var scrollDisplayMath = shouldScrollDisplayMath();
  var touchMathWeight = shouldUseTouchMathWeight();
  // On a desktop, math on white takes the heavier stroke: 11 is the weight 9 gave it while the
  // body text was translucent, a weight dark mode, always opaque, never had.
  var desktopMathBlacker = prefersDarkColors() ? 9 : 11;
  var mathBlacker = iPhoneDevice ? 0 : (touchMathWeight ? 2 : desktopMathBlacker);

  // post.css strokes commutative-diagram glyphs to the same weight.
  document.documentElement.style.setProperty('--math-blacker', String(mathBlacker));

  // amsmath's \text takes the font of the sentence around its formula, so in the italic body
  // of a theorem its words are italic too (amsldoc, "The \text command"); so are \mbox's and
  // \textrm's, which change the family but keep the shape, while \textup and \textnormal stand
  // up. MathJax draws \text upright in glyphs of its own, out of reach of the statement's CSS
  // font-style, so wherever the text around a formula is italic, the text those commands set
  // takes TeX's text italic: -tex-mathit, the cmti of \mathit, not the math italic MathJax gives
  // \textit. The command is read from MathJax's data-latex, which the mtext carries itself or,
  // for the words on either side of a $…$ inside \text, the row holding them carries.
  var SHAPE_KEEPING_TEXT = /^\\(?:text|mbox|hbox|textrm|intertext|shortintertext)(?![A-Za-z])/;

  function enclosingLatex(node) {
    for (; node; node = node.parent) {
      var latex = node.attributes && node.attributes.getExplicit('data-latex');

      if (latex) {
        return latex;
      }
    }

    return '';
  }

  // An equation's tag stays upright, as amsmath sets it in \normalfont; MathJax writes the tag
  // with \text too, in the first cell of the mlabeledtr.
  function inEquationTag(node) {
    for (; node.parent; node = node.parent) {
      if (node.parent.isKind('mlabeledtr') && node.parent.childNodes[0] === node) {
        return true;
      }
    }

    return false;
  }

  function surroundingTextIsItalic(math) {
    var node = math && math.start && math.start.node;
    var element = node && (node.nodeType === 1 ? node : node.parentElement);
    var fontStyle = element ? window.getComputedStyle(element).fontStyle : '';

    return fontStyle === 'italic' || fontStyle.indexOf('oblique') === 0;
  }

  function italicizeTextInItalicSentences(math) {
    var texts = [];

    if (!math.root) {
      return;
    }

    math.root.walkTree(function (node) {
      if (node.isKind('mtext') && !node.attributes.getExplicit('mathvariant') &&
          SHAPE_KEEPING_TEXT.test(enclosingLatex(node)) && !inEquationTag(node)) {
        texts.push(node);
      }
    });

    if (texts.length > 0 && surroundingTextIsItalic(math)) {
      texts.forEach(function (node) {
        node.attributes.set('mathvariant', '-tex-mathit');
      });
    }
  }

  /* A proof ends in amsthm's \openbox, a subproof in the same box filled. The posts write
     \square and \blacksquare, in a proof's QED span or in the tag of a display that ends one;
     there, and only there, they are swapped as MathJax reads them for a phantom that holds the
     box's place, 0.77778em by 0.675em on the baseline, which drawQedBox fills in. Over it,
     smashed and hidden, lies the symbol the post wrote, so that a screen reader still hears
     "white medium square": rules would be read as "empty". Not a macro: the posts never write
     it, so the book (scripts/book/site-macros.tex) needs none. */
  function qedBox(symbol, filled) {
    return '\\class{qed-box' + (filled ? ' qed-box--filled' : '') + '}{\\mathord{' +
      '\\rlap{\\smash{\\class{qed-glyph}{' + symbol + '}}}\\phantom{\\rule{0.77778em}{0.675em}}}}';
  }

  /* selection.js copies a formula as the post wrote it. The TeX MathJax notes on a formula
     (data-latex) is not quite that: its lines are run together, and it is the TeX after a
     prefilter has rewritten it (a QED symbol, below). So the post's TeX is kept before the
     prefilters run, and once the formula is typeset it goes on the formula's element as
     data-tex: an attribute, as main.js copies some formulas' elements when it splits their
     paragraphs, and a copy keeps its attributes. */
  function keepSourceTeX(args) {
    if (args.math.sourceTeX === undefined) {
      args.math.sourceTeX = args.math.math;
    }
  }

  function noteSourceTeX(math) {
    var root = math.typesetRoot;

    if (root && root.setAttribute && math.sourceTeX !== undefined) {
      root.setAttribute('data-tex', math.sourceTeX);
    }
  }

  function qedSymbols(tex) {
    return tex.replace(/\\(black)?square(?![a-zA-Z])/g, function (symbol, black) {
      return qedBox(symbol, !!black);
    });
  }

  function setQedSymbols(args) {
    var math = args.math;
    var node = math.start && math.start.node;
    var element = node && (node.nodeType === Node.ELEMENT_NODE ? node : node.parentNode);

    if (element && element.closest && element.closest('.qed')) {
      math.math = qedSymbols(math.math);
    } else if (math.display) {
      math.math = math.math.replace(/\\tag\*\{[^{}]*\}/g, qedSymbols);
    }
  }

  /* MathJax draws nothing of a phantom, so the QED box's rules go into it once the formula is
     typeset, in the phantom's own units (thousandths of an em, y up), as \openbox sets them:
     \hbox to.77778em{\hfil\vrule\vbox to.675em{\hrule width.6em\vfil\hrule}\vrule\hfil}, the
     rules TeX's 0.4pt at 10pt. They take the text's colour, as the formula's glyphs do, and
     the glyphs' stroke (post.css). */
  var QED_RULES = [[48.9, 0, 40, 675], [88.9, 0, 600, 40], [88.9, 635, 600, 40], [688.9, 0, 40, 675]];
  var QED_FILL = [[48.9, 0, 680, 675]];

  function drawQedBox(math) {
    var root = math.typesetRoot;

    if (!root || !root.querySelectorAll) {
      return;
    }

    root.querySelectorAll('.qed-box').forEach(function (box) {
      var phantom = box.querySelector('[data-mml-node="mphantom"]');
      var glyph = box.querySelector('.qed-glyph');

      if (!phantom || phantom.firstChild) {
        return;
      }

      (box.classList.contains('qed-box--filled') ? QED_FILL : QED_RULES).forEach(function (rule) {
        var rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');

        rect.setAttribute('x', rule[0]);
        rect.setAttribute('y', rule[1]);
        rect.setAttribute('width', rule[2]);
        rect.setAttribute('height', rule[3]);
        phantom.appendChild(rect);
      });

      if (glyph) {
        glyph.setAttribute('display', 'none');
      }
    });
  }

  /* On an iPhone or an iPad the system draws a selection, from the box of each thing WebKit
     finds selected: of each glyph of a formula, as MathJax draws each as a shape of its own.
     WebKit sets a box's top and foot by the boxes before it, so over a displayed formula of
     several rows the highlight came out a staircase, reaching up into the line above it in one
     place and stopping short of the formula's foot in another, where the next paragraph's
     highlight began. Each picture of a displayed formula gets a box as big as it, which draws
     nothing, and where the system draws the selection post.css keeps the glyphs out of it: the
     formula is highlighted as one box. A diagram has a box of its own (tikzcd_renderer.rb). */
  var SELECTION_BOX = 'selection-box';

  function addSelectionBox(math) {
    var root = math.typesetRoot;

    if (!math.display || !root || !root.children) {
      return;
    }

    Array.prototype.forEach.call(root.children, function (picture) {
      var view;
      var box;

      if (picture.localName !== 'svg' || picture.querySelector(':scope > .' + SELECTION_BOX)) {
        return;
      }

      // A numbered display, as wide as the column, has no viewBox: its units are pixels from
      // its corner, and the box is as big as the picture.
      view = (picture.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
      view = view.length === 4 && !view.some(isNaN) ? view : [0, 0, '100%', '100%'];
      box = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
      box.setAttribute('class', SELECTION_BOX);
      box.setAttribute('x', view[0]);
      box.setAttribute('y', view[1]);
      box.setAttribute('width', view[2]);
      box.setAttribute('height', view[3]);
      box.setAttribute('fill', 'none');
      picture.insertBefore(box, picture.firstChild);
    });
  }

  /* A formula in a line breaks where TeX breaks one (The TeXbook, chapter 18): after a
     relation or a binary operator on its outer level, not inside braces, a fraction or a
     \left…\right, at \relpenalty or \binoppenalty (line-breaking.js), but not after its last
     item, before a relation, or where the author wrote \nobreak. The operator ends the line,
     and the space after it is dropped. The classes are those TeX settles on: the − of −x
     and the ∗ of (∗), with nothing on their left to operate on, are no binary operators and
     do not break. A space in a formula, \quad or \, or the \; of \implies, is no place to
     break; an author's \allowbreak, \goodbreak or \break is. MathJax breaks before each
     operator it reads as a Bin or a Rel, before it has settled their classes, and at every
     space: (∗) broke after its "(". Its marks are replaced here by TeX's.

     MathJax breaks only at an operator or a space, and marks a break after an operator only
     where there is a space after it to drop. Such a break is the operator's, made to break
     after it (linebreakstyle). Any other, after an atom with no operator in it (\whitestar,
     \mathbin{\#}, \mathrel R), with no space after it (in script style) or cut before itself
     (below), is carried by an empty space put after it, the space \allowbreak makes.

     The space on either side of a relation, \thickmuskip (5mu plus 5mu), and of a binary
     operator, \medmuskip (4mu plus 2mu minus 4mu), is glue: it stretches and shrinks with the
     spaces of its line, and as much on the left of the operator as on the right. Only
     \thinmuskip (3mu) keeps its width (The TeXbook, chapter 18). line-breaking.js sets such
     glue, but only where it stands between two of the pictures MathJax draws a formula as,
     so the formula is cut at each of them. Where it does not break already, before an
     operator, the cut is carried by an empty space too, one marked as glue alone: no place
     to break (markGlueCuts). */
  var GLUE_SPACING = /^(medium|thick)mathspace$/;

  // A break here drops the space after it, which goes with the break (MathJax's mjx-break).
  function carriesNextSpace(node) {
    var mo = node.isEmbellished ? node.coreMO() : node;

    return !!node.getProperty('breakable') && mo.attributes.get('linebreakstyle') === 'after';
  }

  function authorSpaceBreak(mspace) {
    var linebreak = mspace.attributes.getExplicit('linebreak');

    if (linebreak) {
      return linebreak;
    }

    return mspace.attributes.hasExplicit('width') || !mspace.canBreak ? '' : 'auto';
  }

  function markTeXBreaks(output, node, TEXCLASS) {
    var forcebreak = output.forceInlineBreaks;
    var children = node.childNodes;
    var marked = false;

    function mark(linebreak, child, mo) {
      marked = output.markInlineBreak(marked, forcebreak, linebreak, node, child, mo);
    }

    for (var i = 0; i < children.length; i++) {
      var child = children[i];
      var next = children[i + 1];
      var mo = child.isEmbellished ? child.coreMO() : null;
      var own = mo ? mo.attributes.getExplicit('linebreak') : '';
      var after = !!mo && mo.attributes.get('linebreakstyle') === 'after';
      var space = !!next && !!next.texSpacing();
      var linebreak;
      var glue;
      var cutBefore = false;

      // The glue before this child, where no break of the previous child's or of its own
      // (below) cuts the formula there already. An operator with scripts or an accent (=_A,
      // \stackrel) is cut before itself, as MathJax cuts an operator: carried by a space before
      // it, its glue would be counted twice, as it also breaks after itself (below).
      if (i > 0 && GLUE_SPACING.test(child.texSpacing()) && !child.isKind('mstyle') &&
          !child.isKind('semantics') && !carriesNextSpace(children[i - 1]) &&
          !(own && own !== 'nobreak' && !after)) {
        if (mo && !child.isKind('mo') && !after) {
          child.setProperty('glue', true);
          mark('auto', child, mo);
          cutBefore = true;
        } else {
          glue = child.factory.create('mspace');
          children.splice(i++, 0, glue);
          glue.parent = node;
          glue.inheritAttributesFrom(node);
          glue.attributes.set('linebreakstyle', 'after');
          glue.setProperty('glue', true);
          mark('auto', glue, glue);
        }
      }

      if ((child.isKind('mstyle') && !child.attributes.get('style') &&
           !child.attributes.hasExplicit('mathbackground')) || child.isKind('semantics')) {
        // A change of style or colour is looked into, as MathJax looks into it.
        markTeXBreaks(output, child.childNodes[0], TEXCLASS);

        if (child.getProperty('process-breaks')) {
          child.setProperty('inline-breaks', true);
          child.childNodes[0].setProperty('inline-breaks', true);
          node.parent.setProperty('process-breaks', 'true');
        }
      } else if (child.isKind('mspace')) {
        linebreak = authorSpaceBreak(child);

        if (linebreak && linebreak !== 'nobreak') {
          // As at an operator, what a break here drops is the space after it.
          if (space && !child.attributes.hasExplicit('width')) {
            child.attributes.set('linebreakstyle', 'after');
          }

          mark(linebreak, child);
        }
      } else if (own && own !== 'nobreak' && (after ? next : i > 0)) {
        // \goodbreak or \badbreak, which MathJax sets on the operator beside it.
        mark(own, child, mo);
      } else if (!(own && after) && next && next.texClass !== TEXCLASS.REL &&
                 // Nor before a space: TeX breaks before the \; after the arrow of \implies,
                 // but MathJax would begin the next line with it.
                 !next.isKind('mspace') &&
                 (child.texClass === TEXCLASS.BIN || child.texClass === TEXCLASS.REL)) {
        if (!mo || !space || cutBefore) {
          child = mo = child.factory.create('mspace');
          children.splice(++i, 0, mo);
          mo.parent = node;
          mo.inheritAttributesFrom(node);
        }

        if (space) {
          mo.attributes.set('linebreakstyle', 'after');
        }

        mark('auto', child, mo);
      }
    }
  }

  /* MathJax draws a cut formula as one picture a line, in the order of the nodes that cut it,
     with an mjx-break before each picture but the first for the space the cut drops. Once it
     has, the mjx-break of a cut made for glue alone (markTeXBreaks) is marked as no place to
     break: line-breaking.js gives it no penalty, and post.css keeps the browser from breaking
     there. Should the pictures not match the cuts, nothing is marked. */
  function markGlueCuts(math) {
    var root = math.typesetRoot;
    var pictures;
    var cuts = [];

    if (math.display || !math.root || !root || !root.children) {
      return;
    }

    pictures = Array.prototype.filter.call(root.children, function (child) {
      return child.localName === 'svg';
    });

    math.root.walkTree(function (node) {
      if (node.getProperty('breakable')) {
        cuts.push(node);
      }
    });

    if (cuts.length === 0 || cuts.length !== pictures.length - 1) {
      return;
    }

    cuts.forEach(function (node, index) {
      var space = pictures[index + 1].previousElementSibling;

      if (node.getProperty('glue') && space && space.localName === 'mjx-break') {
        space.setAttribute('data-nobreak', '');
      }
    });
  }

  /* Where a line may break, MathJax leaves a space as wide as the one a break there drops (an
     mjx-break, which line-breaking.js sets as TeX's glue). For a break after an operator
     that is the space after it, which MathJax 4 measures only when getBreakNode hands back
     the operator, and it hands back none: a = b was left as "a=b". */
  function breakInlineMathAsTeX(output) {
    var tree = MathJax._ && MathJax._.core && MathJax._.core.MmlTree;
    var TEXCLASS = tree && tree.MmlNode && tree.MmlNode.TEXCLASS;
    var markInlineBreaks = output && output.markInlineBreaks;
    var factory = output && output.factory;
    var Mo = factory && typeof factory.getNodeClass === 'function' && factory.getNodeClass('mo');
    var wrapper = Mo && Mo.prototype;

    while (wrapper && !Object.prototype.hasOwnProperty.call(wrapper, 'getBreakNode')) {
      wrapper = Object.getPrototypeOf(wrapper);
    }

    // A MathJax without what this needs keeps its own breaks.
    if (!TEXCLASS || !wrapper || typeof markInlineBreaks !== 'function' ||
        typeof output.markInlineBreak !== 'function') {
      return;
    }

    var getBreakNode = wrapper.getBreakNode;

    wrapper.getBreakNode = function (bbox) {
      var found = getBreakNode.call(this, bbox);
      var mo = this.node.isEmbellished ? this.coreMO() : this;

      if (!found[1] && bbox && bbox === this.lineBBox[1] && mo.node.getProperty('forcebreak') &&
          mo.node.attributes.get('linebreakstyle') === 'after') {
        return [this, mo];
      }

      return found;
    };

    output.markInlineBreaks = function (node) {
      if (!node) {
        return;
      }

      try {
        node.parent.setTeXclass(null);
        markTeXBreaks(this, node, TEXCLASS);
      } catch (error) {
        markInlineBreaks.call(this, node);
      }
    };
  }

  /* MathJax stretches a tall delimiter as TeX does, with a length of bar between its ends, and in
     New Computer Modern the bar of a bracket, a parenthesis, a brace or an arrow is one plain
     rectangle. Safari on an iPad draws a lone rectangle wider than it is, its sides rounded out
     to whole pixels, so the middle of a tall bracket looked darker than its ends. Each such bar
     is drawn as two halves instead, the same shape filled and stroked alike, but no lone
     rectangle. A diagram's delimiters are drawn as one path, for the same reason
     (tikzcd_renderer.rb). */
  function splitRectangularBars(output) {
    var font = output && output.font;

    // A MathJax without what this needs draws its bars as they are.
    if (!font || !font.delimiters || !font.variant || typeof font.getStretchVariants !== 'function') {
      return;
    }

    Object.keys(font.delimiters).forEach(function (code) {
      var stretch = font.delimiters[code].stretch;
      var bar = stretch && stretch[1];
      var variant = bar && font.variant[font.getStretchVariants(Number(code))[1]];
      var options = variant && variant.chars[bar] && variant.chars[bar][3];

      if (options && typeof options.p === 'string') {
        options.p = halvedRectangle(options.p) || options.p;
      }
    });
  }

  /* An outline that is a lone rectangle, as the font writes one (MathJax adds its M and Z), as two
     halves, their corners in its order, that meet across its length, overlapping by a hair as the
     pieces of TeX's delimiters do; null for any other outline. Halves that overlapped further
     would stroke their sides twice there, which Chromium draws darker. */
  function halvedRectangle(outline) {
    var points = outline.split('L').map(function (point) {
      return (point.match(/-?\d*\.?\d+/g) || []).map(Number);
    });
    var xs = points.map(function (point) { return point[0]; });
    var ys = points.map(function (point) { return point[1]; });
    var aligned = points.length === 4 && points.every(function (point) { return point.length === 2; }) &&
      ((ys[0] === ys[1] && xs[1] === xs[2] && ys[2] === ys[3] && xs[3] === xs[0]) ||
       (xs[0] === xs[1] && ys[1] === ys[2] && xs[2] === xs[3] && ys[3] === ys[0]));

    if (/[^L\d\s.,-]/.test(outline) || !aligned) {
      return null;
    }

    var tall = Math.max.apply(null, ys) - Math.min.apply(null, ys) >= Math.max.apply(null, xs) - Math.min.apply(null, xs);
    var along = tall ? ys : xs;
    var low = Math.min.apply(null, along);
    var high = Math.max.apply(null, along);
    var middle = Math.round((low + high) / 2);

    function half(from, to) {
      return points.map(function (point, index) {
        var moved = along[index] === low ? from : to;
        return tall ? point[0] + ' ' + moved : moved + ' ' + point[1];
      }).join('L');
    }

    // The font's units are thousandths of an em.
    return half(low, middle + 1) + 'ZM' + half(middle - 1, high);
  }

  window.MathJax = {
    loader: {
      load: ['[tex]/mathtools', '[tex]/unicode', '[tex]/html']
    },
    tex: {
      packages: {'[+]': ['mathtools', 'unicode', 'html']},
      inlineMath: [['\\(', '\\)']],
      displayMath: [['$$', '$$'], ['\\[', '\\]']],
      processEscapes: true,
      macros: {
        // The star is the site's own White Star face (style.scss), drawn by
        // scripts/white_star.py after the Songti SC star Safari used to fill in
        // for the reader's serif face, so that every reader sees one star; the
        // book draws the same (scripts/book/site-macros.tex). It is 1em wide, so
        // scale it down toward \circ's 0.3em and lift it onto the math axis. Its
        // outline is much thinner than \circ's ring, so stroke it (in the glyph's
        // 1000-per-em units) to bring the weight up to match. Unlike the math
        // font's own glyphs, which are paths, this one is real SVG <text> and
        // inherits font-style/weight from the surrounding prose, so an italic
        // statement body would slant it; pin both to normal.
        whitestar: '\\mathbin{\\raise0.07em{\\style{font-size:55%;stroke-width:45px;font-style:normal;font-weight:normal}{\\unicode[White Star]{x2606}}}}',
        lowparen: [
          '\\mathinner{\\mathopen{\\lower .3em {\\bigg(}}#1\\mathclose{\\lower .3em {\\bigg)}}}',
          1
        ]
      }
    },
    options: {
      enableMenu: false,
      // A tap or a click on a formula does nothing. MathJax 4's expression explorer would take
      // it: it boxes the part tapped in blue, shows a help icon, and makes every formula a stop
      // for the Tab key. The menu component, which tex-mml-svg.js loads whatever enableMenu
      // says, sets enableExplorer from these settings, so the explorer is turned off here, with
      // the enrichment it needs, which also works out MathJax's speech and Braille. A screen
      // reader reads the MathML hidden in each formula instead (assistiveMml), as under
      // MathJax 3.
      menuOptions: {
        settings: {
          enrich: false,
          assistiveMml: true
        }
      },
      renderActions: {
        // Before typeset (150), which draws the text. With enrichment on (menuOptions above),
        // also after enrich (30), which works out the speech: a mathvariant set any earlier is
        // read out too, "italic and".
        italicText: [
          120,
          function (doc) {
            for (var math of doc.math) {
              italicizeTextInItalicSentences(math);
            }
          },
          italicizeTextInItalicSentences,
          false
        ],
        // After typeset (150), which makes the formula's SVG.
        qedBox: [
          155,
          function (doc) {
            for (var math of doc.math) {
              drawQedBox(math);
            }
          },
          drawQedBox,
          false
        ],
        sourceTeX: [
          155,
          function (doc) {
            for (var math of doc.math) {
              noteSourceTeX(math);
            }
          },
          noteSourceTeX,
          false
        ],
        selectionBox: [
          155,
          function (doc) {
            for (var math of doc.math) {
              addSelectionBox(math);
            }
          },
          addSelectionBox,
          false
        ],
        // After typeset (150), which cuts an in-line formula into its pictures.
        glueCuts: [
          155,
          function (doc) {
            for (var math of doc.math) {
              markGlueCuts(math);
            }
          },
          markGlueCuts,
          false
        ]
      }
    },
    startup: {
      ready() {
        MathJax.startup.defaultReady();
        MathJax.startup.input.forEach(function (jax) {
          if (jax.name === 'TeX') {
            // A lower priority runs first.
            jax.preFilters.add(keepSourceTeX, 1);
            jax.preFilters.add(setQedSymbols);
          }
        });
        breakInlineMathAsTeX(MathJax.startup.output);
        splitRectangularBars(MathJax.startup.output);
      },
      pageReady() {
        return Promise.all([normalizeInlineMathWhenReady(), loadWhiteStar()]).then(function () {
          return MathJax.startup.defaultPageReady();
        }).then(function () {
          updateDisplayMathOverflow();

          return new Promise(function (resolve) {
            window.requestAnimationFrame(function () {
              updateDisplayMathOverflow();
              resolve();
            });
          });
        });
      }
    },
    output: {
      font: 'mathjax-newcm',
      displayOverflow: scrollDisplayMath ? 'overflow' : 'linebreak',
      linebreaks: {
        inline: true,
        width: '100%',
        lineleading: 0.2
      }
    },
    svg: {
      blacker: mathBlacker,
      fontCache: 'none',
      exFactor: 0.5,
      displayAlign: 'center',
      displayOverflow: scrollDisplayMath ? 'overflow' : 'linebreak',
      linebreaks: {
        inline: true,
        width: '100%',
        lineleading: 0.2
      }
    }
  };
}());
