---
section: proof-theorem-2-4-5
title: Proof
kind: proof
document: 2.4 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: 57430faa9f4adafe28ca99b71734971d6c3ca6ec82871f38ae67919bf39f34e9
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: bbab8ec1b9fe8e31a5ab00a768911a63957d2aa803d77858dedf51c8d4fcfe2d
words: 219
---

Proof. We show that S union the singleton v is linearly dependent if and only if v belongs to the span of S. Suppose that S union the singleton v is linearly dependent. By Proposition 2.4.3, there exists u in S union the singleton v such that u belongs to the span of the set obtained from S union the singleton v by removing u.

If u equals v, then v belongs to the span of S. If u belongs to S, then u belongs to the span of the set obtained from S by removing u, union the singleton v.

Since S is linearly independent, Proposition 2.4.3 gives u does not belong to the span of the set obtained from S by removing u.

Thus, by the Theorem 2.3.13, part one, v belongs to the span of the set obtained from S by removing u, union the singleton u, which equals the span of S.

Conversely, suppose that v belongs to the span of S. Then the span of S union the singleton v, equals the span of S.

Since S equals the set obtained from S union the singleton v by removing v, it follows from Definition 2.4.2 that S union the singleton v is linearly dependent. Taking negations yields the desired equivalence. This completes the proof.
