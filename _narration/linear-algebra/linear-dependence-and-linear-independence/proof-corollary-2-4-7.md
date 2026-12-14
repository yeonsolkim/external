---
section: proof-corollary-2-4-7
title: Proof
kind: proof
document: 2.4 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 635d323e4d609e1f831c65701afb509f056296390c4aabbf76bdb96226611059
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: 06fa4bc2b2f62b6bc76dc34e6022e5248f6062d78f5075c813b81ef22a858530
words: 233
---

Proof. Suppose that S is linearly independent, and let a and b from S to F be representations of the same vector v in V in terms of S. Put K equals the support of a union the support of b. Then the support of the quantity a minus b is contained in K is finite. By Proposition 2.2.3, the sum over s in the support of the quantity a minus b, of the quantity a minus b evaluated at s, times s, equals the sum over s in K, of the quantity a of s minus b of s, times s, which equals the sum over s in the support of a, of a of s times s, minus the sum over s in the support of b, of b of s times s, which equals v minus v, which equals zero in V.

Thus a minus b is a representation of zero in V in terms of S. Since S is linearly independent, Theorem 2.4.6 implies that the support of the quantity a minus b equals the empty set. Hence a equals b. Conversely, suppose that every vector has at most one representation in terms of S. The zero function from S to F is a representation of zero in V, so it is the only such representation. Theorem 2.4.6 therefore implies that S is linearly independent. This completes the proof.
