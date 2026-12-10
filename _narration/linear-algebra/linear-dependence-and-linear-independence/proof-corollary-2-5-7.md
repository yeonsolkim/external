---
section: proof-corollary-2-5-7
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: e3337660236f3aaf714677341daa281ea66d9ab5c3c23c781d3b3e2d5d40e56c
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: ab9d57b39c8673597a74ed2046156daa0d654d6cf67da4cc40cc392c464f2dce
words: 232
---

Proof. Suppose that S is linearly independent, and let c and d from S to F be representations of the same vector v in V in terms of S. Put K equals support of c union support of d. Then support of the function c minus d is contained in K is finite. By Proposition 2.3.3, the sum over s in support of the function c minus d of the function c minus d evaluated at s, times s, equals the sum over s in K of the quantity c of s minus d of s, times s, which equals the sum over s in support of c of c of s times s, minus the sum over s in support of d of d of s times s, which equals v minus v, which equals the zero vector in V.

Thus c minus d is a representation of the zero vector in V in terms of S. Since S is linearly independent, Theorem 2.5.6 implies that support of the function c minus d equals the empty set. Hence c equals d. Conversely, suppose that every vector has at most one representation in terms of S. The zero function from S to F is a representation of the zero vector in V, so it is the only such representation. Theorem 2.5.6 therefore implies that S is linearly independent. This completes the proof.
