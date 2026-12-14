---
section: example-2-2-11
title: Example 2.2.11
kind: example
document: 2.2 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 813a140d63217f19393071881568c1bab856ac429ffd752260edb0dcb673e596
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: e60275b2fd880626a26c53cac3a4b72f5865c12c8eaf4e7fcf561386451a96fa
words: 347
---

Example 2.2.11. The matrices, the matrix with first row one, zero, and second row zero, zero, the matrix with first row zero, one, and second row zero, zero, the matrix with first row zero, zero, and second row one, zero, and the matrix with first row zero, zero, and second row zero, one, generate Mat two by two of R, since for any two by two matrix the following holds: the matrix with first row a one one, a one two, and second row a two one, a two two, equals a one one times the matrix with first row one, zero, and second row zero, zero, plus a one two times the matrix with first row zero, one, and second row zero, zero, plus a two one times the matrix with first row zero, zero, and second row one, zero, plus a two two times the matrix with first row zero, zero, and second row zero, one.

On the other hand, consider the matrices A equals the matrix with first row one, zero, and second row zero, one, B equals the matrix with first row one, one, and second row zero, one, and C equals the matrix with first row one, zero, and second row one, one.

Their linear combinations have the form, alpha A plus beta B plus gamma C, equals the matrix with first row alpha plus beta plus gamma, beta, and second row gamma, alpha plus beta plus gamma.

The two diagonal entries are always equal, so these matrices do not generate Mat two by two of R. It follows that, span of the set consisting of A, B, and C, equals the set of all matrices with first row t, u, and second row v, t, such that t, u, and v belong to R.

Thus the same subspace can be described by a condition on its elements or by a set of vectors that generates it. The condition identifies which vectors belong to the subspace; the generating set identifies the vectors from which the elements of the subspace can be built.
