---
section: proof-proposition-2-5-8
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 10d0d5b7961543f4c0099e4e86a322e49d37160d45915dfa0f2f3125bb3ef9ed
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: a47252213b5a8af1be7c5a24c7f7cc0018a071f1c7f2a0b91ea13954ab013748
words: 267
---

Proof. First, suppose that zero vector in V belongs to S and define a from S to F by, a of t equals one if t equals zero vector in V, and zero if t is not equal to zero vector in V.

Then support of a equals the set containing zero vector in V, and the sum over t in support of a of a of t times t, equals one times zero vector in V, which equals zero vector in V. Since zero vector in V belongs to support of a, S is linearly dependent by Theorem 2.5.6.

Second, if v belongs to V has a representation in terms of the empty set, then it is the empty function. Hence, by Corollary 2.5.7, the empty set is linearly independent.

Third, suppose that S equals the set containing v with v not equal to zero vector in V, and let a from S to F be a representation of zero vector in V. If support of a is not equal to the empty set, then a of v is not equal to zero. Hence we have, the sum over s in support of a of a of s times s, equals the sum over s in the set containing v of a of s times s, which equals a of v times v, which is not equal to zero vector in V, which contradicts the fact that a is a representation of zero vector in V. Thus support of a equals the empty set, so S is linearly independent by Theorem 2.5.6. This completes the proof.
