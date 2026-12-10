---
section: proof-proposition-2-3-14
title: Proof
kind: proof
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 116981fbf73aa10e297268ebcdcb55fee5133e08e725794ed0d9d18766217b31
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 7560cd7185b69c3c1c43ea71c4f8c99b1c051ca65a4d4287051aa923bb824a36
words: 227
---

Proof. If v belongs to span of S, Definition 2.3.8 gives a finite set I and indexed families s i, for i in I, in S, and a i, for i in I, in F, such that v equals the sum over i in I of a i s i.

Put J equal to the set of s i such that i belongs to I, and define c from S to F by c of s equals the sum over i in I such that s i equals s of a i.

If s does not belong to J, the defining sum is empty, so c of s equals zero. Hence the support of c is contained in J, and is finite. By Theorem 2.3.4 applied to i maps to s i, Proposition 2.3.7 part three, and Proposition 2.3.3, v equals the sum over i in I of a i s i, which equals the sum over s in J of the sum over i in I such that s i equals s of a i s, which equals the sum over s in J of c of s times s, which equals the sum over s in the support of c of c of s times s.

Thus c is a representation of v in terms of S. The converse is trivial. This completes the proof.
