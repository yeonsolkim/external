---
section: proof-theorem-2-5-5
title: Proof
kind: proof
document: 2.5 Linear Dependence and Linear Independence
url: /linear-algebra/linear-dependence-and-linear-independence/
source: a0dcf8be8025dd66450d8a034f314e5dbd39f2878d4290cd00b75154ec3af841
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: c7fc8156b18a6b4caedbb1b1eca9e04b55b8bb0276b76443e2a1ca28a54427a7
words: 204
---

Proof. We show that S union the singleton v is linearly dependent if and only if v belongs to the span of S. Suppose that S union the singleton v is linearly dependent. By Proposition 2.5.3, there exists u in S union the singleton v such that u belongs to the span of S union the singleton v, without the singleton u.

If u equals v, then v belongs to the span of S. If u belongs to S, then u belongs to the span of S without the singleton u, union the singleton v.

Since S is linearly independent, Proposition 2.5.3 gives u does not belong to the span of S without the singleton u.

Thus, by the Theorem 2.4.13, part one, v belongs to the span of S without the singleton u, union the singleton u, which equals the span of S.

Conversely, suppose that v belongs to the span of S. Then the span of S union the singleton v, equals the span of S.

Since S equals S union the singleton v, without the singleton v, it follows from Definition 2.5.2 that S union the singleton v is linearly dependent. Taking negations yields the desired equivalence. This completes the proof.
