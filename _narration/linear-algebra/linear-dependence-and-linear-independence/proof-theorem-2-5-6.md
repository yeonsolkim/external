---
section: proof-theorem-2-5-6
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 120fd6ce744a144bf3f301d4135e74d4a38eaea788b1ee7636c3e44663dd9e5f
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-13
body: 56a9d09c12bbda6543f4a378470f2e88fdeae54f3c3916dd05a299636e51453f
words: 357
---

Proof. Suppose that S is linearly dependent. Then there exists v in S such that v belongs to the span of S minus the set containing v. Put T equals S minus the set containing v. By Proposition 2.3.14, there is a representation a from T to F of v in terms of T, so v equals the sum over t in the support of a, of a of t times t.

Define a function a tilde from S to F by a tilde of s equals a of s if s belongs to T, and equals negative one if s equals v.

Then the support of a tilde equals the union of the support of a and the set containing v is finite and the sum over s in the support of a tilde, of a tilde of s times s, equals negative v plus the sum over t in the support of a, of a of t times t, which equals negative v plus v, which equals zero in V.

Hence a tilde is a representation of zero in V in terms of S, and v belongs to the support of a tilde. Conversely, let a from S to F be a representation of zero in V in terms of S with nonempty support. Put I equals the support of a and choose s in I. By Definition 2.3.1, we have, a of s times s plus the sum over t in I minus the set containing s, of a of t times t, equals zero in V.

Since a of s is not equal to zero, s equals the inverse of negative a of s, times the sum over t in I minus the set containing s, of a of t times t, which equals the sum over t in I minus the set containing s, of negative a of s inverse times a of t, times t.

Therefore s belongs to the span of I minus the set containing s, so I is linearly dependent by Proposition 2.5.3. It follows from Proposition 2.5.4 one that S is linearly dependent. This completes the proof.
