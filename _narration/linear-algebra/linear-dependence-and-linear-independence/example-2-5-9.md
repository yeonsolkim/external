---
section: example-2-5-9
title: Example 2.5.9
kind: example
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: a7917b12ec4a1fb6e151ecdaee4284d8d32169cc9863b4df685d99f6ffbe9aa0
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-13
body: f00e14234419a3d7fab230b8b8419ddd95411945d4b0fe63280ee19d1178c16e
words: 290
---

Example 2.5.9. Let n be a nonnegative integer and define, p k of x equals the sum from i equals k to n of x to the i, for k from zero to n.

Then the set S equals the set of p k of x such that k is from zero to n, is linearly independent in F n of x. Indeed, let a from S to F be a representation of the zero polynomial in terms of S, and put a k equals a of p k of x, for k from zero to n. By Proposition 2.3.7, part 2, and Corollary 2.3.6, zero equals the sum from k equals zero to n of a k p k of x, which equals the sum from k equals zero to n of a k times the sum from i equals k to n of x to the i, which equals the sum from k equals zero to n of the sum from i equals k to n of a k x to the i, which equals the sum from i equals zero to n of the sum from k equals zero to i of a k x to the i, which equals the sum from i equals zero to n of the quantity the sum from k equals zero to i of a k, times x to the i.

Comparing coefficients gives the sum from k equals zero to i of a k equals zero for each i from zero to n. Hence a zero equals zero, and subtracting consecutive sums gives a i equals zero for i from one to n. Therefore the support of a equals the empty set, so S is linearly independent by Theorem 2.5.6.
