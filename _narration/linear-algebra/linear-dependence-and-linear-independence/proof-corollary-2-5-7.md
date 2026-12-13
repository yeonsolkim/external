---
section: proof-corollary-2-5-7
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 5df23af9ee3ec02980dc01c04d0b05f8411e1ce1e0d43e9d3f40b33204234815
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-13
body: 69f6c01d102bced738ee3bd8c76ea7c046579ca1fa2d974f1b1d1fb8b7d6dd03
words: 226
---

Proof. Suppose that S is linearly independent, and let a and b from S to F be representations of the same vector v in V in terms of S. Put K equals the support of a union the support of b. Then the support of a minus b, contained in K, is finite. By Proposition 2.3.3, the sum over s in the support of a minus b of the quantity a minus b evaluated at s, times s, equals the sum over s in K of the quantity a of s minus b of s, times s, which equals the sum over s in the support of a of a of s times s, minus the sum over s in the support of b of b of s times s, which equals v minus v, which equals zero in V. Thus a minus b is a representation of zero in V in terms of S. Since S is linearly independent, Theorem 2.5.6 implies that the support of a minus b equals the empty set. Hence a equals b. Conversely, suppose that every vector has at most one representation in terms of S. The zero function from S to F is a representation of zero in V, so it is the only such representation. Theorem 2.5.6 therefore implies that S is linearly independent. This completes the proof.
