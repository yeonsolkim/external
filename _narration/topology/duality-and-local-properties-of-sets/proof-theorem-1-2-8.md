---
section: proof-theorem-1-2-8
title: Proof
kind: proof
document: 1.2 Duality and Local Properties of Sets
url: /topology/duality-and-local-properties-of-sets/
source: f68c27c93f233dbb07dc8129d4f4b762dc1104fcff6bb602b03d2fc45949d243
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-03
body: ad89cf54fb1f92b93b6f4191fa3b1b4690fe58e6449106ec5b8d744c96857545
words: 171
---

Proof. Part one. By Definitions 1.1.6 and 1.2.7, x belongs to the interior of S if and only if S belongs to neighborhoods of x. If S is a neighborhood of x, then S intersect S equals X intersect S, so S is locally equivalent at x to X. Conversely, if S is locally equivalent at x to X, there exists N belonging to neighborhoods of x such that S intersect N equals X intersect N equals N. Thus N is contained in S, so S is a neighborhood of x.

Part two. By the duality principle, the closure of S equals the complement of the interior of S complement. Hence, by part one and Theorem 1.2.6, x belongs to the closure of S if and only if x does not belong to the interior of S complement, if and only if S complement is not locally equivalent at x to X, if and only if S is not locally equivalent at x to the empty set. This completes the proof.
