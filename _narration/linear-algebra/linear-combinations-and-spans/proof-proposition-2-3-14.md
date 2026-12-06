---
section: proof-proposition-2-3-14
title: Proof
kind: proof
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 2f4f1f29411607cda63dba72a9ae75b41db12645e1dad0a8f2748e3d99b6260a
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 79e9e1daa246c2eda8e66bde26f281bc554947dec0258c22b830a8c594fe1a16
words: 231
---

Proof. If v belongs to span of S, Definition 2.3.8 gives a finite set I and indexed families s i, for i in I, in S and a i, for i in I, in F such that, v equals the sum over i in I of a i times s i.

Put J equal to the set of s i such that i belongs to I, and define a from S to F by, a of s equals the sum over all i in I such that s i equals s, of a i.

If s does not belong to J, the defining sum is empty, so a of s equals zero. Hence the support of a is contained in J is finite. By Theorem 2.3.4 applied to i maps to s i, Proposition 2.3.7 part 3, and Proposition 2.3.3, v equals the sum over i in I of a i times s i, which equals the sum over s in J of the sum over all i in I such that s i equals s, of a i times s, which equals the sum over s in J of a of s times s, which equals the sum over s in the support of a of a of s times s.

Thus a is a representation of v in terms of S. The converse is trivial. This completes the proof.
