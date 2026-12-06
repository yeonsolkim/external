---
section: proof-theorem-2-4-13
title: Proof
kind: proof
document: 2.4 The Span Operator
url: /linear-algebra/the-span-operator/
source: ea377b537e3682a3dc17b68a75f9860e8c1ede40725e24ae7684b57076ccfe9b
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: d15c1674058965bd3a4e3c782689daa13daf4c1e7685455339282f06293ea500
words: 225
---

Proof. First, suppose, u belongs to the set difference of the span of S union the set containing v, and the span of S.

By Corollary 2.4.10, there exist s belonging to the span of S and a belonging to F such that, u equals s plus a times v.

Since the span of S is a subspace and u does not belong to the span of S, we must have a is not equal to zero and v does not belong to the span of S. It follows that, v equals a inverse times u minus a inverse times s, belongs to the span of S union the set containing u, which proves the forward implication. Since u and v were arbitrary, the same argument with their roles interchanged proves the backward implication.

Second, since u belongs to the span of S union the set containing v, S union the set containing u is contained in the span of S union the set containing v.

Since the right hand side is closed, Theorem 2.4.4 gives the inclusion, the span of S union the set containing u is contained in the span of S union the set containing v.

The reverse inclusion follows similarly from v belonging to the span of S union the set containing u. Therefore the equality holds. This completes the proof.
