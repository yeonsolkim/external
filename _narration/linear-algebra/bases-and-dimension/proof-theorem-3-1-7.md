---
section: proof-theorem-3-1-7
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: c3c20b99e49d9f01aa49eeef2971bf1ff412469e4518e105eed9092eb3acfd4a
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-13
body: b68374bb1fdd8b6a51d17f96e36955cd49d8dba68d59aba84c1ad25ee917590f
words: 493
---

Proof. We proceed by induction on n equals cardinality of L. If n equals zero, take R equal to the empty set. Then the cardinality of R equals the cardinality of L, which equals zero, and the span of the union of S minus R and L equals the span of S, which equals V. Now suppose that the statement holds for n equals k. Let the cardinality of L equal k plus one and choose ell in L. Put L prime equal to L minus the set containing ell. By Proposition 2.5.4, part 2, L prime is linearly independent, so the induction hypothesis gives R prime contained in S such that the cardinality of R prime equals the cardinality of L prime, which equals k, and the span of the union of S minus R prime and L prime equals V.

Put A equal to S minus R prime. Since L is linearly independent, Theorem 2.5.5 gives ell does not belong to the span of L prime. On the other hand, ell belongs to the span of A union L prime. By Proposition 2.4.11, there exists a finite subset T contained in A such that ell belongs to the span of T union L prime. Among the subsets of T satisfying this condition, choose a minimal one; denote it by T zero. Since ell does not belong to the span of L prime, the set T zero is nonempty. Choose t in T zero and put C equal to the union of T zero minus the set containing t and L prime. By the minimality of T zero, ell belongs to the set difference of the span of C union the set containing t and the span of C.

The exchange property therefore gives the span of C union the set containing t equals the span of C union the set containing ell.

In particular, since C union the set containing ell is contained in the union of A minus the set containing t and L, we have t belongs to the span of C union the set containing ell, which is contained in the span of the union of A minus the set containing t and L.

All other vectors of A union L prime already belong to the union of A minus the set containing t and L. It therefore follows that the span of the union of A minus the set containing t and L equals V.

Now put R equal to R prime union the set containing t. Since t belongs to A, which equals S minus R prime, we have R contained in S and the cardinality of R equals the cardinality of R prime plus one, which equals k plus one, which equals the cardinality of L. Moreover, S minus R equals A minus the set containing t, so the span of the union of S minus R and L equals V. This completes the proof.
