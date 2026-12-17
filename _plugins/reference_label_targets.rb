# frozen_string_literal: true

module ExternalReferenceLabelTargets
  LABEL_PATTERN = %r{
    (?:\*\*|<(?:strong|b)\b[^>]*>)\s*
    (Definition|Theorem|Lemma|Corollary|Proposition|Remark|Example|Principle|Exercise|Figure)\s+
    (\d+(?:\.\d+)+)\.?
    (?=\s|\*|\)|</(?:strong|b)>)
  }x.freeze

  module_function

  def build(site)
    targets_by_scope = {}
    number_targets_by_scope = {}
    baseurl = site.baseurl.to_s.sub(%r{/\z}, "")

    site.posts.docs.each do |post|
      scope = reference_scope(post)
      next if scope.empty?

      scope_targets = (targets_by_scope[scope] ||= {})
      scope_number_targets = (number_targets_by_scope[scope] ||= {})
      page = "#{baseurl}#{post.url}"

      # A post is the section its title numbers. Like a figure, it is a target by its kind
      # only: a bare `4.3` may be a decimal.
      section = section_number(post)
      add_target(scope_targets, "Section #{section}", page) if section

      post.content.to_s.scan(LABEL_PATTERN) do |kind, number|
        href = "#{page}##{anchor_id(kind, number)}"
        label = "#{kind} #{number}"

        add_target(scope_targets, label, href)
        # Figures are numbered on their own: a bare number is always a statement's.
        add_target(scope_number_targets, number, href) unless kind == "Figure"
      end
    end

    targets_by_scope.each do |scope, targets|
      number_targets_by_scope.fetch(scope, {}).each do |number, href|
        targets[number] = href if href
      end
    end

    targets_by_scope.sort.to_h.transform_values { |targets| targets.sort.to_h }
  end

  def add_target(targets, key, href)
    if targets.key?(key) && targets[key] != href
      targets[key] = nil
    else
      targets[key] = href
    end
  end

  def reference_scope(post)
    textbook = Jekyll::CategoryLabels.textbook_category(category_path(post))
    label = Jekyll::CategoryLabels.strip_order_prefix(textbook)

    Jekyll::Utils.slugify(label)
  end

  # `4.3`, as the post's title shows it, or nil when no reference could name it: an
  # unnumbered post, or a number main.js does not read as one (`3`, `III.2`).
  def section_number(post)
    number = Jekyll::CategoryLabels.hierarchical_post_number(post.data["title"], category_path(post))
    number if number&.match?(/\A\d+(?:\.\d+)+\z/)
  end

  def category_path(post)
    post.data["category_path"] || post.data["categories"] || []
  end

  def anchor_id(kind, number)
    "#{kind.downcase}-#{number.tr('.', '-')}"
  end
end

module Jekyll
  class ReferenceLabelTargetsGenerator < Generator
    safe true
    priority :low

    def generate(site)
      site.data["reference_label_targets"] = ExternalReferenceLabelTargets.build(site)
    end
  end
end
