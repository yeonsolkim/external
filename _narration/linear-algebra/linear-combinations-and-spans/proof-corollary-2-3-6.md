---
section: proof-corollary-2-3-6
title: Proof
kind: proof
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 8a2177339d770fe95aed99b95c583ac266182b7ec3e4b09891064584a3ee5501
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 74e9cdc2b3bd148614331d42f07ed3b5e7a7139cda824598351078eb75dd8b3d
words: 224
---

Proof. Let I be the set of integers from zero through n. Define f from K to I by sending each ordered pair to its first coordinate.

By Theorem 2.3.4, the sum, over k in K, of x k, equals the sum, from i equals zero to n, of the sum, over k in f inverse of i, of x k.

Let J i be the set of integers from i through n. Define varphi i from J i to f inverse of i. It sends j to the ordered pair whose first coordinate is i and whose second coordinate is j.

Since varphi i is bijective, by Corollary 2.3.5, the sum, over k in K, of x k, equals the sum, from i equals zero to n, of the sum, from j equals i to n, of x sub i j.

Similarly, we have, the sum, over k in K, of x k, equals the sum, from j equals zero to n, of the sum, from i equals zero to j, of x sub i j.

Therefore, the sum, from i equals zero to n, of the sum, from j equals i to n, of x sub i j, equals the sum, from j equals zero to n, of the sum, from i equals zero to j, of x sub i j. This completes the proof.
