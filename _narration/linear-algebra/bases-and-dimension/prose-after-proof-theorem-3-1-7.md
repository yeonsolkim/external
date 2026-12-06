---
section: prose-after-proof-theorem-3-1-7
title: Theorem 3.1.7 guarantees the existence of a finite basis…
kind: prose
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: 2d69b4a77257332c7e1db8bd14d79b031ebea1595f6c045bab3407c92a61d3ff
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 2d69b4a77257332c7e1db8bd14d79b031ebea1595f6c045bab3407c92a61d3ff
words: 155
---

Theorem 3.1.7 guarantees the existence of a finite basis for every finitely generated vector space. However, it remains to determine whether different bases must have the same cardinality. To establish this invariance, it suffices to show that a finite linearly independent set cannot have more elements than a finite generating set. From a set-theoretic perspective, one way to establish this inequality is to construct an injection from the linearly independent set into the generating set. The exchange property suggests how such an injection might be obtained: introduce the linearly independent vectors one at a time, each time removing a distinct element of the original generating set without losing the generating property. If these replacements can always be carried out, the removed elements form a subset of the generating set with the same cardinality as the linearly independent set. The Steinitz replacement theorem establishes this stronger replacement principle, without requiring the generating set to be finite.
