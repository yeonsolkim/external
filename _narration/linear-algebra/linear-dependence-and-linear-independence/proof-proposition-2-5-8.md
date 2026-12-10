---
section: proof-proposition-2-5-8
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: ffe0bcf2df0be59fca495d1b111cb265d6c5f290061b55d70558b66e6a7c5c7f
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 99ef7023744273d9c925358652da937d3d697092c869ccaa1db331648e0fe5bf
words: 266
---

Proof.

First, suppose that zero vector in V belongs to S and define c from S to F by, c of t equals one if t equals zero vector in V, and zero if t is not equal to zero vector in V.

Then the support of c equals the set containing zero vector in V and, the sum over t in the support of c of c of t times t, equals one times zero vector in V, which equals zero vector in V.

Thus c is a representation of zero vector in V in terms of S with nonempty support, so S is linearly dependent by Theorem 2.5.6.

Second, if v in V has a representation in terms of the empty set, then it is the empty function. Hence, by Corollary 2.5.7, the empty set is linearly independent.

Third, suppose that S equals the set containing v with v not equal to zero vector in V, and let c from S to F be a representation of zero vector in V in terms of S. If the support of c is not equal to the empty set, then c of v is not equal to zero. Hence we have, the sum over s in the support of c of c of s times s, equals c of v times v, which is not equal to zero vector in V, which contradicts the fact that c is a representation of zero vector in V. Thus the support of c equals the empty set, so S is linearly independent by Theorem 2.5.6. This completes the proof.
