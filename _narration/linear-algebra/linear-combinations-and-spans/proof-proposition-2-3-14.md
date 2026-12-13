---
section: proof-proposition-2-3-14
title: Proof
kind: proof
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 9fa00b3189220d93d84b92ec5593fd9617f2c86578e0a7de740a83729a2441f4
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-13
body: 9e42e860ae0678a60473b214cedaba8f1717edf61442c0260bafdab06c737b1f
words: 229
---

Proof. If v belongs to span of S, Definition 2.3.8 gives a finite set I and indexed families s i, for i in I, in S and a i, for i in I, in F such that we have, v equals the sum over i in I of a i times s i.

Put J equal to the set of s i such that i belongs to I, and define a from S to F by a of s equals the sum over i in I such that s i equals s, of a i. If s does not belong to J, the defining sum is empty, so a of s equals zero. Hence support of a is contained in J is finite. By Theorem 2.3.4 applied to i maps to s i, Proposition 2.3.7, part 3, and Proposition 2.3.3, v equals the sum over i in I of a i times s i, which equals the sum over s in J of the sum over i in I such that s i equals s, of a i times s, which equals the sum over s in J of a of s times s, which equals the sum over s in support of a of a of s times s.

Thus a is a representation of v in terms of S. The converse is trivial. This completes the proof.
