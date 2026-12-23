---
section: proof-proposition-1-3-17
title: Proof
kind: proof
document: 1.3 Lattices
url: /linear-algebra/lattices/
source: 4c5d9c2aea66962db71ba97f5c7478c287e99aea75965091568115a03faa6cfa
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-23
body: 6a554b84b31d9da2f977fad653a7e8e5c5a7ffacedd1640e1ed2ec37790b143f
words: 369
---

Proof. Suppose L is graded and rho from L to Z greater than or equal to zero is a rank function on L. Let I equal the interval from a to b be any interval in L and C be a maximal chain in I. Then a and b are the minimum and maximum of C, respectively. Furthermore, since C has the form, a equals x zero, is covered by x one, and so on, up to x sub ell of C, which equals b, we have ell of C equals rho of b minus rho of a. It follows that, ell of the interval from a to b equals ell of C, which equals rho of b minus rho of a. Hence all maximal chains in the interval I have the same length. Furthermore, we have, rho of x equals ell of the interval from bottom to x, plus rho of bottom, which equals ell of the interval from bottom to x, for all x in L, which implies that a rank function is unique. Conversely, suppose that all maximal chains in any interval in L have the same length. Define rho of bottom equals zero. For each interval from bottom to x in L, define rho of x equals ell of the interval from bottom to x. Let x and y belong to L with x is covered by y and let C be a maximal chain in the interval from bottom to x. Then, C prime equals C disjoint union the singleton y is a maximal chain in the interval from bottom to y. It follows from Proposition 1.3.3 that, ell of the interval from bottom to y equals ell of C prime, which equals the cardinality of C prime minus one, which equals the cardinality of C, which equals ell of C plus one, which equals ell of the interval from bottom to x plus one. Therefore, rho of y equals rho of x plus the quantity ell of the interval from bottom to y minus ell of the interval from bottom to x, which equals rho of x plus one. Hence rho is the rank function and L is graded. This completes the proof.
