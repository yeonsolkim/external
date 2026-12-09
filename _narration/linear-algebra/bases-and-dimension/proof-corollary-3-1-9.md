---
section: proof-corollary-3-1-9
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: fe9cae31a8269f2ba4518517b4c939e3d150fe7b3eac16e5a92264d772943f5a
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: c051651f7e4bbbb907b62c7a8d78409790e82c0e5384e3c85a873e0a680a53ad
words: 191
---

Proof. Let B be a finite basis for V, and let gamma be any basis for V. Suppose that the cardinality of gamma is greater than the cardinality of B. Then there exists a finite subset L contained in gamma such that the cardinality of L equals the cardinality of B plus one. Since the set L is linearly independent and B generates V, the Steinitz replacement theorem gives a subset R contained in B such that, the cardinality of R equals the cardinality of L, which equals the cardinality of B plus one, contrary to R is contained in B. Hence the cardinality of gamma is less than or equal to the cardinality of B and gamma is finite. On the other hand, since B is finite and linearly independent and gamma generates V, the Steinitz replacement theorem gives a subset S contained in gamma such that the cardinality of S equals the cardinality of B. Therefore the cardinality of B is less than or equal to the cardinality of gamma. Combining the two inequalities, we obtain the cardinality of B equals the cardinality of gamma. This completes the proof.
