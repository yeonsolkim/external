---
section: proof-theorem-2-5-6
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 5bb8491bbfe2c71ecf1435e4cd93c8fb67db1441a9d10977e1b5dbb31e004823
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 137689454aecb29e9a46d08d1b6c9c1334697c668ee0cd5f7d27a9a5eb9a6588
words: 346
---

Proof. Suppose that S is linearly dependent. Then there exists v in S such that v belongs to the span of S setminus v. Put T equals S setminus v. By Proposition 2.3.14, there is a representation c from T to F of v in terms of T, so, v equals the sum over t in support of c of c of t times t.

Define a function c tilde from S to F by, c tilde of s equals c of s if s belongs to T, and negative one if s equals v.

Then support of c tilde equals support of c union the singleton v, is finite and the sum over s in support of c tilde of c tilde of s times s, equals negative v plus the sum over t in support of c of c of t times t, which equals negative v plus v, which equals the zero vector in V.

Hence c tilde is a representation of the zero vector in V in terms of S, and v belongs to support of c tilde. Conversely, let c from S to F be a representation of the zero vector in V in terms of S with nonempty support. Put I equals support of c and choose s in I. By Definition 2.3.1, we have, c of s times s plus the sum over t in I setminus s of c of t times t, equals the zero vector in V.

Since c of s is not equal to zero, s equals the quantity negative c of s, to the power minus one, times the sum over t in I setminus s of c of t times t, which equals the sum over t in I setminus s of the quantity negative c of s to the power minus one times c of t, times t.

Therefore s belongs to the span of I setminus s, so I is linearly dependent by Proposition 2.5.3. It follows from Proposition 2.5.4, part one, that S is linearly dependent. This completes the proof.
