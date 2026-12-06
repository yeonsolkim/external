---
section: proof-theorem-2-5-6
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 70cbe9f46cba72d9bc513f5eb351eb450a9536c957ea7ec011e135b83dd309e2
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: ca7b74066d5cc95b812b909fd73d2510d4d88b763bee4068cad8120f134a805a
words: 367
---

Proof. Suppose that S is linearly dependent. Then there exists v in S such that v belongs to span of S with v removed. By Proposition 2.3.14, there exists a finite supported function a from S with v removed to F such that v equals the sum, over t in support of a, of a of t times t.

Define a function b from S to F by b of s equals a of s if s belongs to support of a; minus one if s equals v; and zero otherwise.

Then support of b equals support of a union the set containing v, is finite, and the sum, over s in support of b, of b of s times s, equals b of v times v, plus the sum, over s in support of a, of b of s times s, which equals negative the quantity, the sum, over t in support of a, of a of t times t, plus the sum, over s in support of a, of a of s times s, which equals zero vector in V.

Hence b is a representation of zero vector in V in terms of S, and v belongs to support of b. We now prove the converse. Let a from S to F be a representation of zero vector in V with nonempty support. Put I equals support of a and choose s in I. By Definition 2.3.1, we have a of s times s, plus the sum, over t in I with s removed, of a of t times t, equals zero vector in V.

Since a of s is not equal to zero, s equals the quantity negative a of s, raised to the minus one, times the sum, over t in I with s removed, of a of t times t, which equals the sum, over t in I with s removed, of the quantity negative a of s to the minus one times a of t, times t.

Therefore s belongs to span of I with s removed, so I is linearly dependent by Proposition 2.5.3. It follows from Proposition 2.5.4, part one, that S is linearly dependent. This completes the proof.
