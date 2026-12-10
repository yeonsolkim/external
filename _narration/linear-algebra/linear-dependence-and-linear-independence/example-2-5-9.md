---
section: example-2-5-9
title: Example 2.5.9
kind: example
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: eb0835d35864836c8b5b78a47aab322777b8efa5e98c5c12c74fd3488651cfbe
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 1fb823f667309cea6e847ac7257461fef489ffe15571978228450a3ab2a06053
words: 333
---

Example 2.5.9. Let n be a nonnegative integer and define, p k of x equals the sum from i equals k to n of x to the i, for zero less than or equal to k less than or equal to n.

Then the set S equals the set of p k of x such that zero less than or equal to k less than or equal to n, is linearly independent in F n bracket x. Indeed, let c from S to F be a representation of the zero polynomial in terms of S, and put a k equals c of p k of x, for zero less than or equal to k less than or equal to n. By Proposition 2.3.7 part 2 and Corollary 2.3.6, we have, zero equals the sum from k equals zero to n of a k p k of x, which equals the sum from k equals zero to n of a k times the quantity, the sum from i equals k to n of x to the i, which equals the sum from k equals zero to n of the sum from i equals k to n of a k x to the i, which equals the sum from i equals zero to n of the sum from k equals zero to i of a k x to the i, which equals the sum from i equals zero to n of the quantity, the sum from k equals zero to i of a k, times x to the i.

Comparing coefficients gives the sum from k equals zero to i of a k equals zero, for each zero less than or equal to i less than or equal to n. Hence a zero equals zero, and subtracting consecutive sums gives a i equals zero, for one less than or equal to i less than or equal to n. Therefore the support of c equals the empty set, so S is linearly independent by Theorem 2.5.6.
