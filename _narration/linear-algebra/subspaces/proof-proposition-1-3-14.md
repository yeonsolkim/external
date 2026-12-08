---
section: proof-proposition-1-3-14
title: Proof
kind: proof
document: 2.2 Subspaces
url: /linear-algebra/subspaces/
source: 4a406d7b169c67f5868b1d7dd968034ceb657e0b1eaab0682942e3a0dd8cd110
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-08
body: 4af68148bd93c0eac72ddf1dbc5689e2d4ba8199869b9c8d032f6463d520f276
words: 196
---

Proof. Suppose U plus W is a direct sum. Given v in U plus W, let v equals u one plus w one, which equals u two plus w two, where u one and u two are in U, and w one and w two are in W. If u two equals u one plus z for z in V, then w two equals w one minus z. It follows that z belongs to U and z belongs to W. Since U intersect W equals the zero subspace of V, the vector z is the zero vector. Hence u one equals u two and w one equals w two. Conversely, suppose every v in U plus W has a unique expression v equals u plus w, where u belongs to U and w belongs to W. If u equals w then v equals u plus w, which equals two u plus the zero vector in V. Our premise yields u equals two u and w equals the zero vector in V, so u equals w, which equals the zero vector in V. Hence U intersect W equals the zero subspace of V. This completes the proof.
