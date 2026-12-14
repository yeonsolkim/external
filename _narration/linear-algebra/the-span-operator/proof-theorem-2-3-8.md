---
section: proof-theorem-2-3-8
title: Proof
kind: proof
document: 2.3 The Span Operator
url: /linear-algebra/the-span-operator/
source: f4831f431a43c68dda2b33db9bd8ba756961358b86ab365f14254cffd6ff94b3
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: 79dccccfac4825cdace9f6b2abb0582d58ed5d3f20420bab2df16a9a441fab81
words: 340
---

Proof. Suppose first that S is closed. First, choosing I equals the empty set, we have zero V belongs to the span of S, which equals S. Next, let u and v belong to S, and let a belong to F. Since both u plus v and a u are linear combinations of vectors in S, we have, u plus v belongs to the span of S, which equals S, and a u belongs to the span of S, which equals S.

By Theorem 2.1.6, S is a subspace of V. Conversely, suppose that S is a subspace of V. Since span is extensive, we have S is contained in the span of S. It remains to show that the span of S is contained in S. Let v belong to the span of S. By Definitions 2.2.8 and 2.2.9, there exist a finite index set I, u i, for i in I, in S, and a i, for i in I, in F such that, v equals the sum over i in I of a i u i.

We show by mathematical induction on the cardinality of I that v belongs to S. For the base case the cardinality of I equals zero, we have I equals the empty set, so v equals zero V, which belongs to S. Now suppose that every linear combination indexed by a set of cardinality n belongs to S. Let the cardinality of I equal n plus one, and choose j in I. Then, v equals a j u j, plus the sum over i in the set I minus the singleton j of a i u i.

Since S is a subspace, the first summand belongs to S. Since the cardinality of the set I minus the singleton j equals n, the second summand belongs to S by the induction hypothesis. Hence v belongs to S. It follows that the span of S is contained in S. Consequently S equals the span of S and S is closed. This completes the proof.
