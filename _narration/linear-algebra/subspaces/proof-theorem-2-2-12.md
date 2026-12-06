---
section: proof-theorem-2-2-12
title: Proof
kind: proof
document: 2.2 Subspaces
url: /linear-algebra/subspaces/
source: 5fa37d5b9708619e8256ccb01772f776134691ac00751a9f101ff1cc656a46b7
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 32d2db066ca00138449b0be3470b30843009af49d15df07310e6cf2ce7cc8830
words: 235
---

Proof. First, since zero V belongs to U and zero V belongs to W, we have U is contained in U plus W and W is contained in U plus W; we also have zero V belongs to U plus W. If v belongs to U plus W, then there exist u in U and w in W such that v equals u plus w. Hence for any scalar a, a times v equals a times u plus a times w, which belongs to U plus W.

If v one and v two belong to U plus W, then there exist u one and u two in U and w one and w two in W such that v one equals u one plus u one and v two equals w two plus w two. Hence, v one plus v two equals the quantity u one plus u two, plus the quantity w one plus w two, which belongs to U plus W.

Second, let S be a subspace of V that contains both U and W. If v belongs to U plus W, then there exist u in U and w in W such that v equals u plus w. Since u belongs to S and w belongs to S, closedness of S under addition gives u plus w belongs to S. Therefore U plus W is contained in S. This completes the proof.
