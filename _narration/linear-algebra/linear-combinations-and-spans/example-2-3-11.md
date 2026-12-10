---
section: example-2-3-11
title: Example 2.3.11
kind: example
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 1f8c6d2ba4326c98c9be38453c4052ece5ffdcfc3a35a6c4c2370fd1f28e382c
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 9d4311a76f6fede25d0fa0ddc2119a067b285aa8cdefab26734ee13ee9a6fad1
words: 414
---

Example 2.3.11. The matrices, the two by two matrix with first row one and zero, and second row zero and zero, the two by two matrix with first row zero and one, and second row zero and zero, the two by two matrix with first row zero and zero, and second row one and zero, and the two by two matrix with first row zero and zero, and second row zero and one, generate Mat two by two of R since for any two by two matrix the following holds: the two by two matrix with first row a one one and a one two, and second row a two one and a two two, equals a one one times the two by two matrix with first row one and zero, and second row zero and zero, plus a one two times the two by two matrix with first row zero and one, and second row zero and zero, plus a two one times the two by two matrix with first row zero and zero, and second row one and zero, plus a two two times the two by two matrix with first row zero and zero, and second row zero and one.

On the other hand, consider the matrices, A equals the two by two matrix with first row one and zero, and second row zero and one, B equals the two by two matrix with first row one and one, and second row zero and one, and C equals the two by two matrix with first row one and zero, and second row one and one.

Their linear combinations have the form, alpha A plus beta B plus gamma C, equals the two by two matrix with first row alpha plus beta plus gamma and beta, and second row gamma and alpha plus beta plus gamma.

The two diagonal entries are always equal, so these matrices do not generate Mat two by two of R. It follows that span of the set A, B, C, equals the set of all two by two matrices with first row t and u, and second row v and t, such that t, u, and v belong to R.

Thus the same subspace can be described by a condition on its elements or by a set of vectors that generates it. The condition identifies which vectors belong to the subspace; the generating set identifies the vectors from which the elements of the subspace can be built.
