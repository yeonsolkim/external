---
section: proof-theorem-3-1-14
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: d21ea01568f07c7c8297b3742b0d4da60cd8062074060c9c86558e8b2d42604b
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 776f73b72bc006e0bab33da1ebaee7931de461fc62dc505e5a89835c7b2840b9
words: 249
---

Proof. Let dimension V equal n. By Theorem 3.1.11, part one, every linearly independent subset of V has cardinality less than or equal to n. Since W is contained in V, we can define, the set N equals the set of cardinalities of S such that S is contained in W and S is linearly independent.

Since zero belongs to the set N, the set N is nonempty. Furthermore, the set N is finite, since the set N is contained in the set zero, one, and so on, up to n. Therefore there is a maximal element of the set N; denote it by m. Then, we have a linearly independent subset B of W with the cardinality of B equals m. If the span of B is not equal to W, then there is w in W minus the span of B. By Theorem 2.5.5, B union the set containing w is linearly independent and its cardinality is m plus one, which contradicts the fact that m is a maximum of the set N. Therefore B generates W so it is a basis for V. It follows that, dimension W equals the cardinality of B, which equals m, which is less than or equal to n, which equals dimension V.

If dimension W equals dimension V, which equals n, then B is also a basis for V by Corollary 3.1.12. Hence W equals the span of B, which equals V. The converse is trivial. This completes the proof.
