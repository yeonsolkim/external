---
section: proof-theorem-2-4-8
title: Proof
kind: proof
document: 2.4 The Span Operator
url: /linear-algebra/the-span-operator/
source: d081853cedd55420538a3ffc5a156aad66a90990d82713ded03183fad999057f
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: a20adbdc483b3eadd4adb79569cc77a7a26617ab60ff63c2d2fe0c80feb6a50b
words: 338
---

Proof. Suppose first that S is closed. First, choosing I equals the empty set, we have zero V belongs to the span of S, which equals S. Next, let u and v belong to S and a belong to F. Since both u plus v and a u are linear combinations of vectors in S, we have, u plus v belongs to the span of S, which equals S, and a u belongs to the span of S, which equals S.

By Theorem 2.2.2, S is a subspace of V. Conversely, suppose that S is a subspace of V. Since span is extensive, we have S is contained in the span of S. It remains to show that the span of S is contained in S. Let v belong to the span of S. By Definitions 2.3.8 and 2.3.9, there exist a finite index set I, the family u i, for i in I, in S, and the family a i, for i in I, in F such that, v equals the sum over i in I of a i times u i.

We show by mathematical induction on the cardinality of I that v belongs to S. For the base case the cardinality of I equals zero, we have I equals the empty set, so v equals zero V, which belongs to S. Now suppose that every linear combination indexed by a set of cardinality n belongs to S. Let the cardinality of I equal n plus one, and choose j in I. Then, v equals a j times u j, plus the sum over i in I without j of a i times u i.

Since S is a subspace, the first summand belongs to S. Since the cardinality of I without j equals n, the second summand belongs to S by the induction hypothesis. Hence v belongs to S. It follows that the span of S is contained in S. Consequently S equals the span of S and S is closed. This completes the proof.
