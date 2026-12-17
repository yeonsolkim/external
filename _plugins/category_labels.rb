# frozen_string_literal: true

module Jekyll
  module CategoryLabels
    ORDER_PREFIX = /\A(?:(?:[IVXLCDM]+)|(?:\d+))[.)]\s*/i
    NUMBERED_LABEL = /\A((?:[IVXLCDM]+)|(?:\d+(?:\.\d+)*))[.)]\s*/i

    module_function

    def strip_order_prefix(label)
      label.to_s.strip.sub(ORDER_PREFIX, "")
    end

    def numbered_label_parts(label)
      clean_label = label.to_s.strip
      label_match = clean_label.match(NUMBERED_LABEL)
      return ["", clean_label] unless label_match

      visible_label = clean_label.sub(NUMBERED_LABEL, "")
      [label_match[1], visible_label]
    end

    # The contents tree lays the number and the title out in their own grid
    # columns, but running text such as a breadcrumb needs them as one string.
    # A single non-breaking space keeps the number with the title it labels.
    def numbered_label_text(label)
      number, visible_label = numbered_label_parts(label)
      return visible_label if number.empty?

      "#{number}\u00A0#{visible_label}"
    end

    def textbook_category(category_path)
      path = category_path.is_a?(Array) ? category_path : [category_path]

      return path[-2].to_s.strip if path.length >= 3
      return path[1].to_s.strip if path.length >= 2

      ""
    end

    def hierarchical_post_title(title, category_path)
      clean_title = title.to_s.strip
      visible_number = hierarchical_post_number(clean_title, category_path)
      return clean_title unless visible_number

      visible_title = clean_title.sub(NUMBERED_LABEL, "")
      title_gap = "\u00A0\u00A0"

      "#{visible_number}#{title_gap}#{visible_title}"
    end

    # The number a post's title shows, `4.3` for `3. Isomorphisms` in `4. Linear Maps`,
    # or nil for an unnumbered post. `Section 4.3` in prose links to the post by it
    # (_plugins/reference_label_targets.rb).
    def hierarchical_post_number(title, category_path)
      title_match = title.to_s.strip.match(NUMBERED_LABEL)
      return nil unless title_match

      title_number = title_match[1]
      return title_number if title_number.include?(".")

      path = category_path.is_a?(Array) ? category_path : [category_path]
      # The penultimate folder names the textbook and does not contribute to a
      # post number. Only the final folder, the textbook's chapter, precedes it.
      ancestor_numbers = path.last(1).filter_map do |category|
        category.to_s.strip.match(NUMBERED_LABEL)&.[](1)
      end

      ancestor_numbers.empty? ? title_number : (ancestor_numbers + [title_number]).join(".")
    end
  end

  module CategoryLabelFilters
    def strip_category_order_prefix(label)
      CategoryLabels.strip_order_prefix(label)
    end

    def hierarchical_post_title(title, category_path)
      CategoryLabels.hierarchical_post_title(title, category_path)
    end

    def textbook_category(category_path)
      CategoryLabels.textbook_category(category_path)
    end

    def numbered_label_parts(label)
      CategoryLabels.numbered_label_parts(label)
    end

    def numbered_label_text(label)
      CategoryLabels.numbered_label_text(label)
    end
  end
end

Liquid::Template.register_filter(Jekyll::CategoryLabelFilters)
