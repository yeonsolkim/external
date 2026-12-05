---
section: proof-proposition-1-1-4
title: Proof
kind: proof
document: 1.1 Topological Spaces
url: /topology/topological-spaces/
source: 8cae9224ca48c83c144cba0b5051ffe6481b831625313f07cd00e86eb149a605
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-02
revised: 2026-12-05
body: 74c4334807f3d7e0df79fda64ba5f40f87cc675e2b01e199ff2039446a13855b
words: 311
---

Proof. It is clear that the empty set belongs to the topology T. We also have X belongs to the topology T by B one. Let U i, indexed by I, be a family in the topology T. For each i in I, there exists a family B j indexed by J i in the basis B such that the union, over j in J i, of B j, equals U i. It follows that, the union, over i in I, of U i, equals the union, over i in I, of the union, over j in J i, of B j, which belongs to the topology T.

Now let U and V belong to the topology T. For every x belongs to U intersect V, there exist basis elements B one and B two in the basis B such that x belongs to B one, which is contained in U, and x belongs to B two, which is contained in V. By B two, there exists a basis element B three in the basis B such that x belongs to B three, which is contained in B one intersect B two, which is contained in U intersect V. Hence, U intersect V, equals the union of all basis elements B in the basis B such that B is contained in U intersect V, which belongs to the topology T.

Thus the topology T is closed under finite intersections, and so it is a topology on X. Finally, each basis element B in the basis B is itself a union of elements of the basis B, so the basis B is contained in the topology T. Since every member of the topology T is a union of elements of the basis B by construction, the basis B is a basis for the topology T by Definition 1.1.2. This completes the proof.
