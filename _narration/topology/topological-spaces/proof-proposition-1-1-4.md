---
section: proof-proposition-1-1-4
title: Proof
kind: proof
document: 1.1 Topological Spaces
url: /topology/topological-spaces/
source: 549663b1fe35a4966b1f2f1e273c26a3b41e53a3db48bf96d25bc0bc579798cd
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 3adeb191c51f94ddf6165491c9e998cec61d06ee6d9cef5f663fbad3e68fd414
words: 292
---

Proof. It is clear that the empty set belongs to T. We also have X belongs to T by B one. Let U i, for i in I, be a family in T. For each i in I, there exists a family B j, for j in J i, in the basis B such that the union over j in J i of B j, equals U i. It follows that the union over i in I of U i, equals the union over i in I of the union over j in J i of B j, which belongs to T.

Now let U and V belong to T. For every x in U intersect V, there exist basis elements B one and B two in the basis B such that x belongs to B one, which is contained in U, and x belongs to B two, which is contained in V. By B two, there exists a basis element B three in the basis B such that x belongs to B three, which is contained in B one intersect B two, which is contained in U intersect V. Hence U intersect V, equals the union of all basis elements B in the basis B such that B is contained in U intersect V, which belongs to T.

Thus T is closed under finite intersections, and so it is a topology on X. Finally, each basis element B in the basis B is itself a union of elements of the basis B, so the basis B is contained in T. Since every member of T is a union of elements of the basis B by construction, the basis B is a basis for T by Definition 1.1.2. This completes the proof.
