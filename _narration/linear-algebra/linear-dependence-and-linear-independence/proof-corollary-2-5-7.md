---
section: proof-corollary-2-5-7
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 1be9322193dee884258f3f533db87127c639210463105314a1c73ac0e91587f7
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 97effbe276c72290d04315be0d5108fb271a0ac29d8bc890a5502415062790a2
words: 234
---

Proof. Suppose that S is linearly independent, and let a and b from S to F be representations of the same vector v in V. Put K equal to the support of a union the support of b, and define d from S to F by d of s equals a of s minus b of s. Then the support of d is contained in K and is finite. By Proposition 2.3.3, the sum over s in the support of d of d of s times s, equals the sum over s in K of the quantity a of s minus b of s, times s, which equals the sum over s in the support of a of a of s times s, minus the sum over s in the support of b of b of s times s, which equals v minus v, which equals zero vector in V.

Thus d is a representation of zero vector in V in terms of S. Since S is linearly independent, Theorem 2.5.6 implies that the support of d equals the empty set. Hence a equals b. Conversely, suppose that every vector has at most one representation in terms of S. The zero function from S to F is a representation of zero vector in V, so it is the only such representation. Theorem 2.5.6 therefore implies that S is linearly independent. This completes the proof.
