---
section: proof-theorem-3-1-14
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: aacf913be70653b7a352feb94747b4caa88120c74203558fa84a1ba97e524a85
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-10
body: f5d6caa17903b9c78808314d14201ea9c7d62db1d807dad7364658b8b2485fa5
words: 239
---

Proof. Let dimension of V equal n. By Theorem 3.1.11, part one, every linearly independent subset of V has cardinality less than or equal to n. Since W is contained in V, we can define, N equals the set of cardinalities of S such that S is contained in W and S is linearly independent.

Since zero belongs to N, the set N is nonempty. Furthermore, N is finite, since N is contained in the set consisting of zero, one, and so on, up to n. Therefore there is a maximal element of N; denote it by m. Then, we have a linearly independent subset B of W with cardinality of B equal to m. If span of B is not equal to W, then there is w in W minus span of B. By Theorem 2.5.5, B union the singleton w is linearly independent and its cardinality is m plus one, which contradicts the fact that m is a maximum of N. Therefore B generates W so it is a basis for V. It follows that, dimension of W equals the cardinality of B, which equals m, which is less than or equal to n, which equals dimension of V.

If dimension of W equals dimension of V equals n, then B is also a basis for V by Corollary 3.1.12. Hence W equals span of B, which equals V. The converse is trivial. This completes the proof.
