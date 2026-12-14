---
section: proof-theorem-3-1-7
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: 86f1aa8f3d0dd6d3a4776d149151ca2bbad137f58b18f6943a68da8e65d53cac
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: 367ba2a1ad37f8270e0168e4448cc887828e675f367171449ebcf802fa328975
words: 437
---

Proof. We proceed by induction on n equals the cardinality of L. If n equals zero, take R equals the empty set. Then the cardinality of R equals the cardinality of L equals zero, and span of S minus R union L, equals span of S, equals V. Now suppose that the statement holds for n equals k. Let the cardinality of L equal k plus one and choose ell in L. Put L prime equals L minus the singleton ell. By Proposition 2.4.4 part two, L prime is linearly independent, so the induction hypothesis gives R prime contained in S such that the cardinality of R prime equals the cardinality of L prime equals k, and span of S minus R prime union L prime, equals V.

Put A equals S minus R prime. Since L is linearly independent, Theorem 2.4.5 gives ell does not belong to span of L prime. On the other hand, ell belongs to span of A union L prime. By Proposition 2.3.11, there exists a finite subset T contained in A such that ell belongs to span of T union L prime. Among the subsets of T satisfying this condition, choose a minimal one; denote it by T zero. Since ell does not belong to span of L prime, the set T zero is nonempty. Choose t in T zero and put C equals the quantity T zero minus the singleton t, union L prime. By the minimality of T zero, ell belongs to span of C union the singleton t, minus span of C.

The exchange property therefore gives, span of C union the singleton t, equals span of C union the singleton ell.

In particular, since C union the singleton ell is contained in the quantity A minus the singleton t, union L, we have, t belongs to span of C union the singleton ell, which is contained in span of the quantity A minus the singleton t, union L.

All other vectors of A union L prime already belong to the quantity A minus the singleton t, union L. It therefore follows that span of the quantity A minus the singleton t, union L, equals V.

Now put R equals R prime union the singleton t. Since t belongs to A equals S minus R prime, we have R contained in S and the cardinality of R equals the cardinality of R prime plus one, equals k plus one, equals the cardinality of L.

Moreover, S minus R equals A minus the singleton t, so span of S minus R union L, equals V. This completes the proof.
