---
section: proof-theorem-4-1-7
title: Proof
kind: proof
document: 4.1 Linear Maps and Spaces of Linear Maps
url: /linear-algebra/linear-maps-and-spaces-of-linear-maps/
source: 58b35eec0c4317d3fdbdd7280ff38a5e70f8d7aec920e30c7d4ffc9ed0448ba8
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-13
body: a24a01b0da4990050c6336ab4d566f484bf546ac3f9fdc2fce360bb407b80715
words: 468
---

Proof. For each v in V, let a v be its unique representation in terms of the basis B. Define tau from V to W by v maps to the sum over beta in support of a v of a v of beta times f of beta.

For beta in the basis B, the unique representation of beta in terms of the basis B satisfies a beta of beta equals one and support of a beta equals the singleton beta. Hence tau of beta equals f of beta for all beta in the basis B. We now show the linearity of tau. Let u and v be in V and lambda be in F, and put S equals support of a u, union support of a v.

Since a sub lambda u plus v equals lambda a u plus a v by uniqueness of representation in terms of the basis B, we have support of a sub lambda u plus v is contained in S. Therefore tau of the quantity lambda u plus v, equals the sum over beta in support of a sub lambda u plus v of a sub lambda u plus v of beta times f of beta, which equals the sum over beta in S of a sub lambda u plus v of beta times f of beta, which equals the sum over beta in S of the quantity lambda a u of beta plus a v of beta, times f of beta, which equals lambda times the sum over beta in S of a u of beta times f of beta, plus the sum over beta in S of a v of beta times f of beta, which equals lambda times the sum over beta in support of a u of a u of beta times f of beta, plus the sum over beta in support of a v of a v of beta times f of beta, which equals lambda tau of u plus tau of v.

Hence tau is linear. Suppose that tau is a linear map from V to W such that tau of beta equals f of beta for all beta in the basis B. For v in V, it follows from Theorem 4.1.5 that tau of v equals tau evaluated at the sum over beta in support of a v of a v of beta times beta, which equals the sum over beta in support of a v of a v of beta times tau of beta, which equals the sum over beta in support of a v of a v of beta times f of beta.

Therefore, the condition tau of beta equals f of beta for all beta in the basis B determines the unique map tau in Hom of V W. This completes the proof.
