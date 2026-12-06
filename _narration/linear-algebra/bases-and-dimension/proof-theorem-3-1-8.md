---
section: proof-theorem-3-1-8
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: 3a71e2b704f06b3bd74b577b7e0fdd7bbc52291bd7c1d15c04e8fad03bfc7abe
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: f1658d258037713c1f155c514dcf7da1dc8c06c00323cd5a74ffa28b3b921781
words: 489
---

Proof.

We proceed by induction on n equals the cardinality of L. If n equals zero, take R equals the empty set. Then the cardinality of R equals the cardinality of L, which equals zero, and the span of the union of S minus R and L, equals the span of S, which equals V. Now suppose that the statement holds for n equals k. Let the cardinality of L equal k plus one, and choose ell in L. Put L prime equals L minus the singleton containing ell. By Proposition 2.5.4, part two, L prime is linearly independent, so the induction hypothesis gives R prime contained in S such that the cardinality of R prime equals the cardinality of L prime, which equals k, and the span of the union of S minus R prime and L prime, equals V.

Put A equals S minus R prime. Since L is linearly independent, Theorem 2.5.5 gives ell does not belong to the span of L prime. On the other hand, ell belongs to the span of A union L prime. By Proposition 2.4.11, there exists a finite subset T contained in A such that ell belongs to the span of T union L prime. Among the subsets of T satisfying this condition, choose a minimal one; denote it by T naught. Since ell does not belong to the span of L prime, the set T naught is nonempty. Choose t in T naught and put C equals the union of T naught minus the singleton containing t, and L prime. By the minimality of T naught, ell belongs to the set difference of the span of C union the singleton containing t, and the span of C.

The exchange property therefore gives the span of C union the singleton containing t, equals the span of C union the singleton containing ell.

In particular, since C union the singleton containing ell is contained in the union of A minus the singleton containing t, and L, we have, t belongs to the span of C union the singleton containing ell, which is contained in the span of the union of A minus the singleton containing t, and L.

All other vectors of A union L prime already belong to the union of A minus the singleton containing t, and L. It therefore follows that the span of the union of A minus the singleton containing t, and L, equals V.

Now put R equals R prime union the singleton containing t. Since t belongs to A, which equals S minus R prime, we have R contained in S and the cardinality of R equals the cardinality of R prime plus one, which equals k plus one, which equals the cardinality of L.

Moreover, S minus R equals A minus the singleton containing t, so the span of the union of S minus R and L, equals V. This completes the proof.
