---
section: example-2-4-9
title: Example 2.4.9
kind: example
document: 2.4 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 4c699356098a348802b692a4f88fff4f5ec4c8eb03138d15d920b6bb11620740
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: f1a9fd557f594cc34b4e703b9c30404710772bb52f7adf3dc724b6bcea8459c4
words: 329
---

Example 2.4.9. Let n be a nonnegative integer and define, p k of x equals the sum from i equals k to n of x to the i, for zero less than or equal to k less than or equal to n.

Then the set S equals the set of p k of x such that zero less than or equal to k less than or equal to n, is linearly independent in F n of x. Indeed, let a from S to F be a representation of the zero polynomial in terms of S, and put a k equals a of p k of x, for zero less than or equal to k less than or equal to n. By Proposition 2.2.7 part 2 and Corollary 2.2.6, zero equals the sum from k equals zero to n of a k p k of x, which equals the sum from k equals zero to n of a k times the sum from i equals k to n of x to the i, which equals the sum from k equals zero to n of the sum from i equals k to n of a k x to the i, which equals the sum from i equals zero to n of the sum from k equals zero to i of a k x to the i, which equals the sum from i equals zero to n of the quantity, the sum from k equals zero to i of a k, times x to the i.

Comparing coefficients gives the sum from k equals zero to i of a k equals zero for each zero less than or equal to i less than or equal to n. Hence a zero equals zero, and subtracting consecutive sums gives a i equals zero for one less than or equal to i less than or equal to n. Therefore the support of a equals the empty set, so S is linearly independent by Theorem 2.4.6.
