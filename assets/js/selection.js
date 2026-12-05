/*
 * A post's selection, as it looks and as it copies.
 *
 * The browser's own highlight does a post's body badly. Safari paints each word and each space
 * apart, and the spaces of a justified line, narrowed for line-breaking.js, overlap the words
 * beside them, so that every space shows as a darker stripe in the translucent highlight. A
 * formula, which MathJax draws as a picture, is not painted at all, and each line's highlight
 * is as tall as whatever the line holds. A copy leaves the formulas out and puts a line break
 * where each one stood.
 *
 * So the body's highlight is turned off (post.css) and the selection is painted here instead:
 * one bar a line, from the first thing selected on the line to the last, formulas included. A
 * bar is as tall as its line, so that the bars of consecutive lines meet; a displayed formula's
 * bar, as wide as the formula, reaches up and down to the lines around it; the space between
 * paragraphs is left white. Code blocks keep the browser's highlight, as their ruled background
 * would hide a bar behind them. And a copy that takes in the body is written here as plain
 * text, each formula as the post wrote it: $…$ within a line, $$…$$ between blank lines.
 *
 * On an iPhone or an iPad the system draws the selection itself, over the page, so there it is
 * left alone; a copy is written here all the same.
 */
(function () {
  'use strict';

  var SPACE = /[\t\n\f\r ]/;
  var SPACES = /[\t\n\f\r ]+/g;
  /* Not text of the post: a formula's hidden MathML (its TeX is copied instead), a diagram's
     labels (the diagram is painted as a whole and not copied), a footnote's way back to its
     mark. */
  var SKIPPED = 'script, style, noscript, template, svg, mjx-assistive-mml, a.reversefootnote';
  /* A line within a paragraph meets the next where the gap between them is less than this
     share of a line: the soft lines of one paragraph, the items of a list. A blank line between
     paragraphs is wider. Copied, the same gap is a line break, and a wider one a blank line. */
  var NEXT_LINE = 0.5;
  /* A displayed formula sits in its paragraph with some space above and below; its bar reaches
     the lines next to it across that space, if it is no wider than this many lines. */
  var DISPLAY_REACH = 2;

  var probe = document.createRange();

  function postArticle() {
    return document.querySelector('article.post');
  }

  function postBody() {
    return document.querySelector('article.post .post-body');
  }

  function isElement(node) {
    return !!node && node.nodeType === Node.ELEMENT_NODE;
  }

  function contentLength(node) {
    return node.nodeType === Node.TEXT_NODE ? node.length : node.childNodes.length;
  }

  // Whether the range takes in any of the node's content, not merely a point at its edge.
  function overlaps(range, node) {
    var test = document.createRange();

    test.setStart(node, 0);
    test.setEnd(range.endContainer, range.endOffset);

    if (test.collapsed) {
      return false;
    }

    test.setStart(range.startContainer, range.startOffset);
    test.setEnd(node, contentLength(node));
    return !test.collapsed;
  }

  // Whether the range takes in the beginning of the element: nothing visible of it is left out.
  function startsWithin(range, element) {
    var before = document.createRange();

    before.setStart(element, 0);
    before.setEnd(range.startContainer, range.startOffset);
    return before.collapsed || before.toString().trim() === '';
  }

  function isDisplayFormula(container) {
    return container.getAttribute('display') === 'true';
  }

  function styleCache() {
    var styles = new Map();

    return function (element) {
      var style = styles.get(element);

      if (!style) {
        style = window.getComputedStyle(element);
        styles.set(element, style);
      }

      return style;
    };
  }

  function lineHeightOf(style) {
    var lineHeight = parseFloat(style.lineHeight);

    return isNaN(lineHeight) ? 1.2 * parseFloat(style.fontSize) : lineHeight;
  }

  /* The slot of a run of text in its line: as tall as the line, about the box the browser
     gives the text, which is as tall as the font. Where the line is shorter than the font, as
     in a table, the slot is shorter than the text's box, as CSS has it; else a row's slot would
     reach into the next. */
  function slotOf(rect, lineHeight) {
    var lead = (lineHeight - rect.height) / 2;

    return { top: rect.top - lead, bottom: rect.bottom + lead, lineHeight: lineHeight };
  }

  // An element in the flow of a line: its box is one of the line's, not one of its own.
  function isInline(style) {
    return style.display === 'contents' || style.display.indexOf('inline') === 0 ||
      style.display.indexOf('ruby') === 0;
  }

  /* A formula's TeX as the post wrote it, which mathjax-config.js notes on the formula
     (data-tex); failing that, the TeX MathJax read, which it notes on the formula's MathML. */
  function formulaTeX(container) {
    var noted = container.querySelector('mjx-assistive-mml > math[data-latex]') ||
      container.querySelector('[data-latex]');

    if (container.hasAttribute('data-tex')) {
      return container.getAttribute('data-tex').trim();
    }

    return noted ? noted.getAttribute('data-latex').trim() : '';
  }

  /* ---- Copying ---- */

  // The label of a list item, which post.css draws: on the item, or on the paragraph a loose
  // item opens with.
  function itemLabel(item, style) {
    var host = item.firstElementChild && item.firstElementChild.tagName === 'P' ?
      item.firstElementChild : item;
    var label = window.getComputedStyle(host, '::before').content;

    if (host.hasAttribute('data-marker-text')) {
      return host.getAttribute('data-marker-text');
    }

    if (item.hasAttribute('data-marker-text')) {
      return item.getAttribute('data-marker-text');
    }

    return /^".*"$/.test(label) && style.display === 'list-item' ? label.slice(1, -1) : '';
  }

  /* Text as it reads: the special spaces the posts' scripts put in (a label's U+2004 in
     Safari, no-break spaces) become plain ones, and the invisible breaks and joiners go. */
  function clean(text) {
    return text.replace(/[­​⁠﻿]/g, '').replace(/[  ]/g, ' ');
  }

  /*
   * The range as plain text. Spaces collapse as the page sets them, except where it keeps them
   * (code). A block starts a new line, or a blank line if a line's space or more stands
   * between it and the text before it; a displayed formula stands on a line of its own between
   * blank lines. A list item's label comes first, a table's cells are separated by tabs, and
   * the space after a statement's label, which the page sets as a box of its own, is a space.
   */
  function plainText(range) {
    var style = styleCache();
    var out = '';
    var owedBreak = 0;
    var owedSpace = false;
    var owedLabel = '';
    var last = null;
    var top = range.commonAncestorContainer;
    var element = isElement(top) ? top : top.parentElement;

    // Where a piece of what was written stands: the line of a character (slotOf) or the box of
    // an element.
    function slot(at) {
      var rect;
      var lineHeight;

      if (at.element) {
        rect = at.element.getBoundingClientRect();
        return { top: rect.top, bottom: rect.bottom, lineHeight: lineHeightOf(style(at.element)) };
      }

      probe.setStart(at.node, at.offset);
      probe.setEnd(at.node, at.offset + 1);
      lineHeight = lineHeightOf(style(at.node.parentElement));
      return slotOf(probe.getBoundingClientRect(), lineHeight);
    }

    function standsApart(above, below) {
      var upper = slot(above);
      var lower = slot(below);

      return lower.top - upper.bottom > NEXT_LINE * lower.lineHeight;
    }

    function write(value, first, end) {
      var breaks;
      var trailing;

      if (owedBreak && out) {
        breaks = owedBreak === 2 || (last && standsApart(last, first)) ? 2 : 1;
        out = out.replace(/[ \t]+$/, '');
        trailing = out.length - out.replace(/\n+$/, '').length;
        out += '\n\n'.slice(0, Math.max(0, breaks - trailing));
      } else if (owedSpace && out && !/\s$/.test(out)) {
        out += ' ';
      }

      owedBreak = 0;
      owedSpace = false;

      if (owedLabel) {
        out += owedLabel + ' ';
        owedLabel = '';
      }

      out += value;
      last = end;
    }

    function lineBreak() {
      if (out) {
        out = out.replace(/[ \t]+$/, '') + '\n';
      }

      owedBreak = 0;
      owedSpace = false;
    }

    function collapsedText(node, from, to) {
      var value = node.nodeValue.slice(from, to);
      var core = value.replace(/^[\t\n\f\r ]+/, '');
      var start = from + value.length - core.length;

      core = core.replace(/[\t\n\f\r ]+$/, '');

      if (start > from) {
        owedSpace = true;
      }

      if (core) {
        write(clean(core.replace(SPACES, ' ')), { node: node, offset: start },
          { node: node, offset: start + core.length - 1 });

        if (start + core.length < to) {
          owedSpace = true;
        }
      }
    }

    function text(node) {
      var from = node === range.startContainer ? range.startOffset : 0;
      var to = node === range.endContainer ? range.endOffset : node.length;
      var collapse = style(node.parentElement).whiteSpaceCollapse;
      var whiteSpace = style(node.parentElement).whiteSpace;
      var lines;
      var at;

      if (from >= to) {
        return;
      }

      if (!collapse) {
        collapse = /^(pre|pre-wrap|break-spaces)$/.test(whiteSpace) ? 'preserve' :
          (whiteSpace === 'pre-line' ? 'preserve-breaks' : 'collapse');
      }

      if (collapse === 'collapse') {
        collapsedText(node, from, to);
      } else if (collapse === 'preserve-breaks') {
        lines = node.nodeValue.slice(from, to).split('\n');
        at = from;
        lines.forEach(function (line, index) {
          if (index > 0) {
            lineBreak();
          }

          collapsedText(node, at, at + line.length);
          at += line.length + 1;
        });
      } else {
        write(clean(node.nodeValue.slice(from, to)), { node: node, offset: from },
          { node: node, offset: to - 1 });
      }
    }

    function formula(container) {
      var tex;

      if (!overlaps(range, container) || !(tex = formulaTeX(container))) {
        return;
      }

      // A displayed formula of several lines has its $$ on lines of their own, as a post sets it.
      if (isDisplayFormula(container)) {
        owedBreak = 2;
        write(tex.indexOf('\n') === -1 ? '$$' + tex + '$$' : '$$\n' + tex + '\n$$',
          { element: container }, { element: container });
        owedBreak = 2;
      } else {
        write('$' + tex + '$', { element: container }, { element: container });
      }
    }

    function children(parent) {
      var child;

      for (child = parent.firstChild; child; child = child.nextSibling) {
        if (!range.intersectsNode(child)) {
          continue;
        }

        if (child.nodeType === Node.TEXT_NODE) {
          text(child);
        } else if (isElement(child)) {
          visit(child);
        }
      }
    }

    function visit(node) {
      var computed;

      if (node.matches(SKIPPED)) {
        return;
      }

      if (node.tagName === 'MJX-CONTAINER') {
        formula(node);
        return;
      }

      // The space after a statement's label, which the page sets as a box of its own.
      if (node.classList.contains('math-label-gap')) {
        owedSpace = true;
        return;
      }

      if (node.tagName === 'BR') {
        lineBreak();
        return;
      }

      computed = style(node);

      if (computed.display === 'none') {
        return;
      }

      if (node.tagName === 'IMG') {
        if (node.alt) {
          write(node.alt, { element: node }, { element: node });
        }

        return;
      }

      // A proof's QED symbol stands apart from its last word.
      if (node.classList.contains('qed')) {
        owedSpace = true;
      }

      if (computed.display === 'table-cell') {
        if (node.previousElementSibling && out && !/\n$/.test(out)) {
          out = out.replace(/ +$/, '') + '\t';
          owedSpace = false;
        }

        children(node);
      } else if (isInline(computed)) {
        children(node);
      } else {
        owedBreak = Math.max(owedBreak, 1);

        if (computed.display === 'list-item' && startsWithin(range, node)) {
          owedLabel = itemLabel(node, computed);
        }

        children(node);
        owedBreak = Math.max(owedBreak, 1);
        owedLabel = '';
      }
    }

    if (element && element.closest('mjx-container')) {
      formula(element.closest('mjx-container'));
    } else if (!element || element.closest(SKIPPED)) {
      return '';
    } else if (top.nodeType === Node.TEXT_NODE) {
      text(top);
    } else {
      if (style(top).display === 'list-item' && startsWithin(range, top)) {
        owedLabel = itemLabel(top, style(top));
      }

      children(top);
    }

    return out.replace(/\s+$/, '');
  }

  function inField(node) {
    var element = isElement(node) ? node : node && node.parentElement;

    return !!element && !!element.closest('input, textarea, [contenteditable=""], [contenteditable="true"]');
  }

  function copySelection(event) {
    var selection = window.getSelection();
    var body = postBody();
    var ranges = [];
    var index;
    var text;

    if (!body || !event.clipboardData || !selection || selection.isCollapsed ||
        inField(event.target) || inField(selection.anchorNode)) {
      return;
    }

    for (index = 0; index < selection.rangeCount; index += 1) {
      ranges.push(selection.getRangeAt(index));
    }

    if (!ranges.some(function (range) { return range.intersectsNode(body); })) {
      return;
    }

    text = ranges.map(plainText).filter(Boolean).join('\n');

    if (text) {
      event.clipboardData.setData('text/plain', text);
      event.preventDefault();
    }
  }

  /* ---- Painting ---- */

  var layer = null;
  var bars = [];
  var frame = 0;

  /* The pieces of the selection in the body, each with the box it is painted in: a run of text
     on one line, without the spaces at its ends (a line's last space would reach into the
     margin), each piece of a formula, a diagram. Each knows the block whose line it is on and
     its slot in that line: a text's as tall as the line (slotOf), a picture's its own box. */
  function selectedPieces(range, body, style) {
    var pieces = [];
    var blocks = new Map();
    var clips = new Map();

    function blockOf(element) {
      var block = blocks.get(element);
      var current;

      if (block === undefined) {
        for (current = element; current !== body && isInline(style(current)); current = current.parentElement) {
          // A line's own elements, formulas set in a line among them.
        }

        block = current;
        blocks.set(element, block);
      }

      return block;
    }

    // What of the box is in view, from the element up: a formula, a diagram or a table may
    // scroll sideways.
    function clip(rect, element) {
      var box = { left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom };
      var current;
      var edges;
      var computed;
      var outer;

      for (current = element; current && current !== body; current = current.parentElement) {
        edges = clips.get(current);

        if (edges === undefined) {
          computed = style(current);
          edges = null;

          if (!isInline(computed) && (computed.overflowX !== 'visible' || computed.overflowY !== 'visible')) {
            outer = current.getBoundingClientRect();
            edges = {
              left: outer.left + current.clientLeft,
              top: outer.top + current.clientTop
            };
            edges.right = edges.left + current.clientWidth;
            edges.bottom = edges.top + current.clientHeight;
          }

          clips.set(current, edges);
        }

        if (edges) {
          box.left = Math.max(box.left, edges.left);
          box.right = Math.min(box.right, edges.right);
          box.top = Math.max(box.top, edges.top);
          box.bottom = Math.min(box.bottom, edges.bottom);
        }
      }

      return box.right > box.left && box.bottom > box.top ? box : null;
    }

    function addPicture(element, block, display) {
      var box = clip(element.getBoundingClientRect(), element.parentElement);

      if (box) {
        box.slotTop = box.top;
        box.slotBottom = box.bottom;
        box.block = block;
        box.display = display;
        box.lineHeight = lineHeightOf(style(block));
        pieces.push(box);
      }
    }

    // A piece of a line as text is: its box as the browser gives it, in the element.
    function addLinePiece(rect, element) {
      var lineHeight = lineHeightOf(style(element));
      var slot = slotOf(rect, lineHeight);
      var box = rect.width > 0 && rect.height > 0 && clip(rect, element);

      // Of the slot too, only what is in view.
      slot = box && clip({ left: rect.left, right: rect.right, top: slot.top, bottom: slot.bottom }, element);

      if (!box || !slot) {
        return;
      }

      box.slotTop = slot.top;
      box.slotBottom = slot.bottom;
      box.block = blockOf(element);
      box.display = false;
      box.lineHeight = lineHeight;
      pieces.push(box);
    }

    function addText(node) {
      var value = node.nodeValue;
      var from = node === range.startContainer ? range.startOffset : 0;
      var to = node === range.endContainer ? range.endOffset : node.length;
      var parent = node.parentElement;

      while (from < to && SPACE.test(value.charAt(from))) {
        from += 1;
      }

      while (to > from && SPACE.test(value.charAt(to - 1))) {
        to -= 1;
      }

      if (from >= to || !parent) {
        return;
      }

      probe.setStart(node, from);
      probe.setEnd(node, to);

      Array.prototype.forEach.call(probe.getClientRects(), function (rect) {
        addLinePiece(rect, parent);
      });
    }

    function visit(node) {
      var computed;
      var child;

      if (node.nodeType === Node.TEXT_NODE) {
        addText(node);
        return;
      }

      if (!isElement(node) || node.matches('pre, ' + SKIPPED)) {
        return;
      }

      if (node.tagName === 'MJX-CONTAINER') {
        if (overlaps(range, node)) {
          Array.prototype.forEach.call(node.children, function (part) {
            if (part.localName === 'svg') {
              addPicture(part, isDisplayFormula(node) ? node : blockOf(node.parentElement), isDisplayFormula(node));
            }
          });
        }

        return;
      }

      // The hyphen line-breaking.js ends a line with, which post.css draws, goes with the line
      // if the selection runs on past it.
      if (node.classList.contains('typeset-hyphen')) {
        if (overlaps(range, node)) {
          addLinePiece(node.getBoundingClientRect(), node);
        }

        return;
      }

      if (node.classList.contains('commutative-diagram') || node.tagName === 'IMG') {
        if (overlaps(range, node)) {
          child = node.tagName === 'IMG' ? node : node.querySelector('svg');
          computed = style(node);

          if (child) {
            addPicture(child, isInline(computed) ? blockOf(node.parentElement) : node, !isInline(computed));
          }
        }

        return;
      }

      if (style(node).display === 'none') {
        return;
      }

      for (child = node.firstChild; child; child = child.nextSibling) {
        if (range.intersectsNode(child)) {
          visit(child);
        }
      }
    }

    var start = range.commonAncestorContainer;

    if (!range.intersectsNode(body)) {
      return pieces;
    }

    if (!body.contains(start)) {
      start = body;
    }

    if (start.nodeType === Node.TEXT_NODE) {
      start = start.parentElement;
    }

    if (start.closest('pre')) {
      return pieces;
    }

    if (start.closest('mjx-container')) {
      visit(start.closest('mjx-container'));
    } else {
      visit(start);
    }

    return pieces;
  }

  /* The pieces gathered into lines, a line's pieces into one bar from the first to the last,
     no wider than its block's text: a line's slot is the union of its pieces' slots, and
     consecutive lines meet halfway between them. A displayed formula's line, which has its
     own block, reaches the lines next to it. */
  function selectedLines(pieces, style) {
    var byBlock = new Map();
    var lines = [];
    var contentBoxes = new Map();

    function contentBox(block) {
      var box = contentBoxes.get(block);
      var computed;
      var rect;

      if (!box) {
        computed = style(block);
        rect = block.getBoundingClientRect();
        box = {
          left: rect.left + parseFloat(computed.borderLeftWidth) + parseFloat(computed.paddingLeft),
          right: rect.right - parseFloat(computed.borderRightWidth) - parseFloat(computed.paddingRight)
        };
        contentBoxes.set(block, box);
      }

      return box;
    }

    // A line's text reaches no further than its block's: a space at a line's end hangs into
    // the margin.
    pieces.forEach(function (piece) {
      var list = byBlock.get(piece.block);
      var edges;

      if (!piece.display) {
        edges = contentBox(piece.block);
        piece.left = Math.max(piece.left, edges.left);
        piece.right = Math.min(piece.right, edges.right);

        if (piece.right - piece.left < 0.5) {
          return;
        }
      }

      if (!list) {
        list = [];
        byBlock.set(piece.block, list);
      }

      list.push(piece);
    });

    byBlock.forEach(function (list, block) {
      var line = null;

      list.sort(function (a, b) {
        return (a.top + a.bottom) - (b.top + b.bottom);
      });

      // A piece is on the line before it if its middle is within that line's height, or if
      // the two share much of their height: a superscript, a tall formula.
      list.forEach(function (piece) {
        var middle = (piece.top + piece.bottom) / 2;
        var shared = line && Math.min(line.bottom, piece.bottom) - Math.max(line.top, piece.top);

        if (line && (piece.display || (middle >= line.top && middle <= line.bottom) ||
            shared > 0.3 * Math.min(line.bottom - line.top, piece.bottom - piece.top))) {
          line.left = Math.min(line.left, piece.left);
          line.right = Math.max(line.right, piece.right);
          line.top = Math.min(line.top, piece.top);
          line.bottom = Math.max(line.bottom, piece.bottom);
          line.slotTop = Math.min(line.slotTop, piece.slotTop);
          line.slotBottom = Math.max(line.slotBottom, piece.slotBottom);
          line.lineHeight = Math.max(line.lineHeight, piece.lineHeight);
        } else {
          line = {
            left: piece.left,
            right: piece.right,
            top: piece.top,
            bottom: piece.bottom,
            slotTop: piece.slotTop,
            slotBottom: piece.slotBottom,
            lineHeight: piece.lineHeight,
            display: piece.display,
            cell: block.closest('td, th')
          };
          lines.push(line);
        }
      });
    });

    lines = lines.filter(function (line) {
      return line.right > line.left;
    }).sort(function (a, b) {
      return a.slotTop - b.slotTop;
    });

    lines.forEach(function (line, index) {
      var next = lines[index + 1];
      var gap;
      var lineHeight;

      if (!next || next.cell !== line.cell) {
        return;
      }

      gap = next.slotTop - line.slotBottom;
      lineHeight = Math.max(line.display ? 0 : line.lineHeight, next.display ? 0 : next.lineHeight) ||
        line.lineHeight;

      if (line.display && next.display) {
        if (gap <= DISPLAY_REACH * lineHeight) {
          line.slotBottom = next.slotTop = (line.slotBottom + next.slotTop) / 2;
        }
      } else if (line.display || next.display) {
        if (gap <= DISPLAY_REACH * lineHeight) {
          if (line.display) {
            line.slotBottom = next.slotTop;
          } else {
            next.slotTop = line.slotBottom;
          }
        }
      } else if (gap <= NEXT_LINE * lineHeight) {
        line.slotBottom = next.slotTop = (line.slotBottom + next.slotTop) / 2;
      }
    });

    // Lines that touch meet exactly, so that the rounding to the screen's pixels neither parts
    // them nor lays one over the other: the rows of a table, one cell above another.
    lines.forEach(function (line, index) {
      var next;
      var other;

      for (next = index + 1; next < lines.length && lines[next].slotTop <= line.slotBottom + 1; next += 1) {
        other = lines[next];

        if (Math.abs(other.slotTop - line.slotBottom) <= 1 && other.left < line.right && other.right > line.left) {
          line.slotBottom = other.slotTop = (line.slotBottom + other.slotTop) / 2;
        }
      }
    });

    return lines;
  }

  function showActive() {
    if (layer) {
      layer.classList.toggle('selection-layer--inactive', !document.hasFocus());
    }
  }

  function paint(lines) {
    var article = postArticle();
    var origin;
    var scale = window.devicePixelRatio || 1;

    function snap(value) {
      return Math.round(value * scale) / scale;
    }

    if (!layer) {
      if (!lines.length || !article) {
        return;
      }

      layer = document.createElement('div');
      layer.className = 'selection-layer';
      layer.setAttribute('aria-hidden', 'true');
      article.appendChild(layer);
      showActive();
    }

    origin = layer.getBoundingClientRect();

    lines.forEach(function (line, index) {
      var bar = bars[index];
      var left = snap(line.left);
      var right = snap(line.right);
      var top = snap(line.slotTop);
      var bottom = snap(line.slotBottom);

      if (!bar) {
        bar = layer.appendChild(document.createElement('div'));
        bars.push(bar);
      }

      bar.style.left = (left - origin.left) + 'px';
      bar.style.top = (top - origin.top) + 'px';
      bar.style.width = (right - left) + 'px';
      bar.style.height = (bottom - top) + 'px';
    });

    while (bars.length > lines.length) {
      layer.removeChild(bars.pop());
    }
  }

  function draw() {
    var selection = window.getSelection();
    var body = postBody();
    var style;
    var pieces = [];
    var index;

    frame = 0;

    if (body && selection && !selection.isCollapsed) {
      style = styleCache();

      for (index = 0; index < selection.rangeCount; index += 1) {
        pieces = pieces.concat(selectedPieces(selection.getRangeAt(index), body, style));
      }
    }

    paint(pieces.length ? selectedLines(pieces, style) : []);
  }

  function drawSoon() {
    if (!frame) {
      frame = window.requestAnimationFrame(draw);
    }
  }

  function isAppleTouchDevice() {
    return /iPad|iPhone|iPod/.test(navigator.userAgent || '') ||
      (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  }

  function start() {
    var article = postArticle();
    var body = postBody();

    if (!article || !body) {
      return;
    }

    document.addEventListener('copy', copySelection);

    if (isAppleTouchDevice() || !window.getSelection || typeof window.requestAnimationFrame !== 'function') {
      return;
    }

    article.classList.add('selection-drawn');
    document.addEventListener('selectionchange', drawSoon);
    window.addEventListener('resize', drawSoon);
    window.addEventListener('focus', showActive);
    window.addEventListener('blur', showActive);

    // A formula, a diagram or a table scrolled sideways moves its part of the selection.
    document.addEventListener('scroll', function (event) {
      if (event.target !== document && layer && bars.length) {
        drawSoon();
      }
    }, true);

    // The lines change with the column's width (line-breaking.js sets them again) and the fonts.
    if (typeof window.ResizeObserver === 'function') {
      new window.ResizeObserver(function () {
        if (bars.length) {
          drawSoon();
        }
      }).observe(body);
    }

    if (typeof window.MutationObserver === 'function') {
      new window.MutationObserver(function () {
        if (bars.length) {
          drawSoon();
        }
      }).observe(body, { childList: true, subtree: true });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start, { once: true });
  } else {
    start();
  }
}());
