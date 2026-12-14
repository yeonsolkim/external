---
section: proof-proposition-2-4-8
title: Proof
kind: proof
document: 2.4 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 9de9f83e6d4f691e500b5d53151e8e84f4752d986c53fe431d233e4edb372517
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: 7851ec18a1d68b80a93a715029dcc593a50ee1cdf34cf931c3f1b065370c2a4b
words: 256
---

Proof. First, suppose that zero in V belongs to S and define a from S to F by, a of t equals one if t equals zero in V, and equals zero if t is not equal to zero in V. Then the support of a equals the set containing zero in V and, the sum over t in the support of a of a of t times t, equals one times zero in V, which equals zero in V. Thus a is a representation of zero in V in terms of S with nonempty support, so S is linearly dependent by Theorem 2.4.6.

Second, if v in V has a representation in terms of the empty set, then it is the empty function. Hence, by Corollary 2.4.7, the empty set is linearly independent.

Third, suppose that S equals the set containing v, with v not equal to zero in V, and let a from S to F be a representation of zero in V in terms of S. If the support of a is not equal to the empty set, then a of v is not equal to zero. Hence we have, the sum over s in the support of a of a of s times s, equals a of v times v, which is not equal to zero in V, which contradicts the fact that a is a representation of zero in V. Thus the support of a equals the empty set, so S is linearly independent by Theorem 2.4.6. This completes the proof.
