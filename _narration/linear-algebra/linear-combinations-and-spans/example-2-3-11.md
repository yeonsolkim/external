---
section: example-2-3-11
title: Example 2.3.11
kind: example
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 449b65f3097a20dbee30933fc33670dd925570c3575fabe1c168ae010cf98979
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 7de283862da76773e3f4967090b46d51a02a5fa59c1f97a0511587e54c3e9346
words: 346
---

Example 2.3.11. The matrices, the matrix with first row one, zero, and second row zero, zero; the matrix with first row zero, one, and second row zero, zero; the matrix with first row zero, zero, and second row one, zero; and the matrix with first row zero, zero, and second row zero, one, generate Mat sub two by two of R since for any two by two matrix the following holds: the matrix with first row a one one, a one two, and second row a two one, a two two, equals a one one times the matrix with first row one, zero, and second row zero, zero, plus a one two times the matrix with first row zero, one, and second row zero, zero, plus a two one times the matrix with first row zero, zero, and second row one, zero, plus a two two times the matrix with first row zero, zero, and second row zero, one.

On the other hand, consider the matrices, A equals the matrix with first row one, zero, and second row zero, one; B equals the matrix with first row one, one, and second row zero, one; and C equals the matrix with first row one, zero, and second row one, one.

Their linear combinations have the form, alpha A plus beta B plus gamma C, equals the matrix with first row alpha plus beta plus gamma, beta, and second row gamma, alpha plus beta plus gamma.

The two diagonal entries are always equal, so these matrices do not generate Mat sub two by two of R. It follows that span of the set A, B, C, equals the set of all matrices with first row t, u, and second row v, t, such that t, u, and v are in R.

Thus the same subspace can be described by a condition on its elements or by a set of vectors that generates it. The condition identifies which vectors belong to the subspace; the generating set identifies the vectors from which the elements of the subspace can be built.
