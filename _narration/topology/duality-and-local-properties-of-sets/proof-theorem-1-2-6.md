---
section: proof-theorem-1-2-6
title: Proof
kind: proof
document: 1.2 Duality and Local Properties of Sets
url: /topology/duality-and-local-properties-of-sets/
source: 30e4ccf953ccdf6f02384cdcab57dfb95e37e544578758e9a0badd331388c922
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-02
body: b942b1a4349da52f9e0ba9c17b55a4af774d90b0605314081f223f07e8ed60d7
words: 390
---

Proof. Define a ternary predicate phi by, phi of S one, S two, S three, if and only if there exists U in the topology T such that S three is contained in U and S one intersect U equals S two intersect U.

Then its dual is the predicate phi dual such that, phi dual of S one, S two, S three, if and only if there exists F in C such that F is contained in S three and S one union F equals S two union F.

Let x belong to X and let S and T be subsets of X. By Definition 1.2.5, we have, S is locally equivalent at x to T if and only if phi of S, T, the singleton x, and S is dually locally equivalent at x to T if and only if phi dual of S, T, the singleton x complement.

Since S intersect U equals T intersect U if and only if S union U complement equals T union U complement for all U contained in X, S is locally equivalent at x to T if and only if phi of S, T, the singleton x, which is equivalent to there exists U in the topology T such that the singleton x is contained in U and S intersect U equals T intersect U, which is equivalent to there exists U in the topology T such that the singleton x is contained in U and S union U complement equals T union U complement, which is equivalent to there exists F in C such that F is contained in the singleton x complement and S union F equals T union F, which is equivalent to phi dual of S, T, the singleton x complement, which is equivalent to S is dually locally equivalent at x to T, proving that the relation locally equivalent at x is self-dual. The duality principle now gives, S is locally equivalent at x to T if and only if phi of S, T, the singleton x, which is equivalent to phi dual of S complement, T complement, the singleton x complement, which is equivalent to S complement is dually locally equivalent at x to T complement, which is equivalent to S complement is locally equivalent at x to T complement. This completes the proof.
