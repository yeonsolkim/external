---
section: proof-proposition-2-2-14
title: Proof
kind: proof
document: 2.2 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: f8017f8af702dedd3dedd0e91de8e6732a607b83420674a985016427cf3ba28c
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: a2c5d92ade712fc8ec5a6631e374e76dac88766b5e533a875f892a9edeb380d4
words: 223
---

Proof. If v belongs to span of S, Definition 2.2.8 gives a finite set I and indexed families s i, for i in I, in S and a i, for i in I, in F such that, v equals the sum, over i in I, of a i s i.

Put J equals the set of s i such that i belongs to I, and define a from S to F by, a of s equals the sum, over i in I such that s i equals s, of a i.

If s does not belong to J, the defining sum is empty, so a of s equals zero. Hence support of a is contained in J is finite. By Theorem 2.2.4 applied to i maps to s i, Proposition 2.2.7 part three, and Proposition 2.2.3, v equals the sum, over i in I, of a i s i, which equals the sum, over s in J, of the sum, over i in I such that s i equals s, of a i s, which equals the sum, over s in J, of a of s times s, which equals the sum, over s in support of a, of a of s times s.

Thus a is a representation of v in terms of S. The converse is trivial. This completes the proof.
