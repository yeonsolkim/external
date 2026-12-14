---
section: proof-theorem-2-4-6
title: Proof
kind: proof
document: 2.4 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: c62827e9cb270e59d41f17b3f3e2888ff29e689c42cf1d1b9fd0650bd4b8f041
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: c990c40bd555cdeb845eb3eddb6cd87125c277945e0e32a605c2755e218afeec
words: 361
---

Proof. Suppose that S is linearly dependent. Then there exists v in S such that v belongs to the span of S minus the set containing v. Put T equal to S minus the set containing v. By Proposition 2.2.14, there is a representation a from T to F of v in terms of T, so, v equals the sum, over t in the support of a, of a of t times t.

Define a function a tilde from S to F by, a tilde of s equals a of s if s belongs to T, and equals minus one if s equals v.

Then the support of a tilde equals the support of a union the set containing v, is finite and the sum, over s in the support of a tilde, of a tilde of s times s, equals minus v plus the sum, over t in the support of a, of a of t times t, which equals minus v plus v, which equals zero in V.

Hence a tilde is a representation of zero in V in terms of S, and v belongs to the support of a tilde. Conversely, let a from S to F be a representation of zero in V in terms of S with nonempty support. Put I equal to the support of a and choose s in I. By Definition 2.2.1, we have, a of s times s plus the sum, over t in I minus the set containing s, of a of t times t, equals zero in V.

Since a of s is not equal to zero, s equals the inverse of the quantity minus a of s, times the sum, over t in I minus the set containing s, of a of t times t, which equals the sum, over t in I minus the set containing s, of the quantity minus a of s inverse times a of t, times t.

Therefore s belongs to the span of I minus the set containing s, so I is linearly dependent by Proposition 2.4.3. It follows from Proposition 2.4.4, part one, that S is linearly dependent. This completes the proof.
