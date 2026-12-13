---
section: proof-theorem-3-1-13
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: 103d5f2c270cb7e1ab985d719f246dd5efb354f773465ab9c71593338dfbf076
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-13
body: e69c883f47a09e9cfd11ac4ae982e697e94841ec086eb2fc88bc0eb98af85e01
words: 238
---

Proof. Let dimension of V equal n. By Theorem 3.1.10, part one, every linearly independent subset of V has cardinality less than or equal to n. Since W is contained in V, we can define, N equals the set of cardinalities of S such that S is contained in W and is linearly independent.

Since zero belongs to N, the set N is nonempty. Furthermore, N is finite, since N is contained in the set whose elements are zero, one, and so on, up to n. Therefore there is a maximal element of N; denote it by m. Then, we have a linearly independent subset B of W with cardinality of B equal to m. If span of B is not equal to W, then there is w in W minus span of B. By Theorem 2.5.5, B union the singleton set containing w is linearly independent and its cardinality is m plus one, which contradicts the fact that m is a maximum of N. Therefore B generates W so it is a basis for V. It follows that, dimension of W equals cardinality of B, which equals m, which is at most n, which equals dimension of V.

If dimension of W equals dimension of V, which equals n, then B is also a basis for V by Corollary 3.1.11. Hence W equals span of B, which equals V. The converse is trivial. This completes the proof.
