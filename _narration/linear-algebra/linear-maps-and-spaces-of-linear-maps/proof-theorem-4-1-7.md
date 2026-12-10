---
section: proof-theorem-4-1-7
title: Proof
kind: proof
document: 4.1 Linear Maps and Spaces of Linear Maps
url: /linear-algebra/linear-maps-and-spaces-of-linear-maps/
source: 575013ddff952901d6c054e73fd516e6723a4663497ac262d0f2fd3522dfc0ec
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 79f75490720d9fb1336e3ca5614635ca54fb3132c5c57345c2a26cdcf50094b1
words: 465
---

Proof. For each v in V, let c v be its coordinate function with respect to basis B. Define tau from V to W by sending v to the sum, over beta in support of c v, of c v of beta times f of beta.

For beta in basis B, the unique representation of beta in terms of basis B satisfies c beta of beta equals one, and support of c beta equals the set containing beta. Hence tau of beta equals f of beta for all beta in basis B. We now show the linearity of tau. Let u and v in V and a in F, and put S equals support of c u union support of c v.

Since c sub the quantity a u plus v equals a c u plus c v by Proposition 4.1.3, we have support of c sub the quantity a u plus v is contained in S. Therefore tau of the quantity a u plus v, equals the sum, over beta in support of c sub the quantity a u plus v, of c sub the quantity a u plus v of beta times f of beta, which equals the sum, over beta in S, of c sub the quantity a u plus v of beta times f of beta, which equals the sum, over beta in S, of the quantity a times c u of beta plus c v of beta, multiplied by f of beta, which equals a times the sum, over beta in S, of c u of beta times f of beta, plus the sum, over beta in S, of c v of beta times f of beta, which equals a times the sum, over beta in support of c u, of c u of beta times f of beta, plus the sum, over beta in support of c v, of c v of beta times f of beta, which equals a tau of u plus tau of v.

Hence tau is linear. Suppose that tau is a linear map from V to W such that tau of beta equals f of beta for all beta in basis B. For v in V, it follows from Theorem 4.1.5 that tau of v, equals tau of the sum, over beta in support of c v, of c v of beta times beta, which equals the sum, over beta in support of c v, of c v of beta times tau of beta, which equals the sum, over beta in support of c v, of c v of beta times f of beta.

Therefore, the condition tau of beta equals f of beta for all beta in basis B determines the unique map tau belongs to Hom V W. This completes the proof.
