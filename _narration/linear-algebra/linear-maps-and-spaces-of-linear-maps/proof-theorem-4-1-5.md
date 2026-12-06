---
section: proof-theorem-4-1-5
title: Proof
kind: proof
document: 4.1 Linear Maps and Spaces of Linear Maps
url: /linear-algebra/linear-maps-and-spaces-of-linear-maps/
source: 0bb3fcc74bb5c71d71f40de36fee5f3880f0e04b656c8c2a94e402684de5afb6
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 3c16296043fd90cc951904566019b89c9b15c5ecc28205c7490db62c8c8c9f1d
words: 219
---

Proof. Suppose that tau is linear. We proceed by induction on n equals the cardinality of I. If n equals zero, then tau of the sum over i in I of a i v i, equals tau of zero V, which equals zero W, which equals the sum over i in I of a i tau of v i.

We now suppose that the statements holds for n equals k. Let the cardinality of I equal k plus one and choose i prime in I. Define I prime equals I minus the singleton i prime. Since the cardinality of I prime equals k, by induction hypothesis and linearity, tau of the sum over i in I of a i v i, equals tau of the quantity a i prime v i prime plus the sum over i in I prime of a i v i, which equals tau of a i prime v i prime, plus tau of the sum over i in I prime of a i v i, which equals a i prime tau of v i prime, plus the sum over i in I prime of a i tau of v i, which equals the sum over i in I of a i tau of v i.

The backward implication is trivial. This completes the proof.
