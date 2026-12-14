---
section: proof-theorem-3-1-13
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: ff7651f1fc4a28a4a05137ce88759545b7da8c58b9c632b95624e27dcba0068c
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: bf3eb309e8504cab0088f45e00978632ee4bc413fa399e84e1260338eca7e7bd
words: 237
---

Proof. Let dimension of V equal n. By Theorem 3.1.10, part one, every linearly independent subset of V has cardinality less than or equal to n. Since W is contained in V, we can define, N equals the set of cardinalities of S such that S is contained in W and S is linearly independent. Since zero belongs to N, the set N is nonempty. Furthermore, N is finite, since N is contained in the set zero, one, and so on, up to n. Therefore there is a maximal element of N; denote it by m. Then, we have a linearly independent subset B of W with cardinality of B equal to m. If span of B is not equal to W, then there is w belonging to W minus span of B. By Theorem 2.4.5, B union the singleton w is linearly independent and its cardinality is m plus one, which contradicts the fact that m is a maximum of N. Therefore B generates W so it is a basis for V. It follows that, dimension of W equals cardinality of B, which equals m, which is less than or equal to n, which equals dimension of V. If dimension of W equals dimension of V equals n, then B is also a basis for V by Corollary 3.1.11. Hence W equals span of B, which equals V. The converse is trivial. This completes the proof.
