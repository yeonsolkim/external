---
section: proof-theorem-2-3-13
title: Proof
kind: proof
document: 2.3 The Span Operator
url: /linear-algebra/the-span-operator/
source: e32735da8b8950860a5a99c61adc10a00fdea91480c42027eb4cbfe99bcc44ef
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: d9bb0dc9ea0abbe22b253fd7906e8e49b03915e18cd339f326fb8a782f7c8297
words: 226
---

Proof. First, suppose u belongs to the span of S union the set containing v, minus the span of S.

By Corollary 2.3.10, there exist s in the span of S and a in F such that u equals s plus a times v.

Since the span of S is a subspace and u does not belong to the span of S, we must have a is not equal to zero and v does not belong to the span of S. It follows that v equals a to the minus one times u, minus a to the minus one times s, which belongs to the span of S union the set containing u, which proves the forward implication. Since u and v were arbitrary, the same argument with their roles interchanged proves the backward implication.

Second, since u belongs to the span of S union the set containing v, S union the set containing u, is contained in the span of S union the set containing v.

Since the right hand side is closed, Theorem 2.3.4 gives the inclusion, the span of S union the set containing u, is contained in the span of S union the set containing v.

The reverse inclusion follows similarly from v belongs to the span of S union the set containing u. Therefore the equality holds. This completes the proof.
