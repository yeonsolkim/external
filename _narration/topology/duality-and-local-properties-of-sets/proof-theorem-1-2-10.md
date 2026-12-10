---
section: proof-theorem-1-2-10
title: Proof
kind: proof
document: 1.2 Duality and Local Properties of Sets
url: /topology/duality-and-local-properties-of-sets/
source: 00ab3675adb368bd77dacde0ab85b957b6d4f3201206cb872bb8043ef86fe098
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-04
body: 34eb0f6ef33e632ef10570c8a01ae081fa803cbf2d1537a7efd93b7be9266bd8
words: 173
---

Proof. Part one. By Definitions 1.1.6 and 1.2.8, x belongs to the interior of S if and only if S belongs to the neighborhoods of x. If S is a neighborhood of x, then S intersect S equals X intersect S, so S is locally equivalent to X at x. Conversely, if S is locally equivalent to X at x, there exists N belonging to the neighborhoods of x such that S intersect N equals X intersect N equals N. Thus N is contained in S, so S is a neighborhood of x.

Part two. By the duality principle, the closure of S equals the complement of the interior of S complement. Hence, by part one and Theorem 1.2.7, x belongs to the closure of S if and only if x does not belong to the interior of S complement, if and only if S complement is not locally equivalent to X at x, if and only if S is not locally equivalent to the empty set at x. This completes the proof.
