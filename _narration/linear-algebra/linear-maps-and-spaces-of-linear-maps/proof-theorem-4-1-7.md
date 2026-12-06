---
section: proof-theorem-4-1-7
title: Proof
kind: proof
document: 4.1 Linear Maps and Spaces of Linear Maps
url: /linear-algebra/linear-maps-and-spaces-of-linear-maps/
source: 6da82f206d3e5f46940ce79b2cf03ff42744353bf40c57cd7e5cd0f1ac627f37
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 44eb0f31e182c89ccebad6b8dec8b4addfc1756fb8caca70df0770a91e9683ba
words: 515
---

Proof. Let v belong to V and let c v B from B to F be the representation of v in terms of B. Define tau from V to W, by sending v to the sum over b in the support of c v B, of c v B of b times f of b.

Since B is linearly independent, v belongs to B has the unique representation, such that c v B of v equals one and the support of c v B equals the set containing v. Hence tau of b equals f of b for all b in B. We now show the linearity of tau. Let S equal the support of c u B, union the support of c v B.

Since c sub the quantity a u plus v, upper B, equals a c u B plus c v B by Proposition 4.1.3, we have the support of c sub the quantity a u plus v, upper B, is contained in S. Therefore tau of the quantity a u plus v, equals the sum over b in the support of c sub the quantity a u plus v, upper B, of c sub the quantity a u plus v, upper B, of b times f of b, which equals the sum over b in S of c sub the quantity a u plus v, upper B, of b times f of b, which equals the sum over b in S of the quantity a c u B of b plus c v B of b, times f of b, which equals a times the sum over b in S of c u B of b times f of b, plus the sum over b in S of c v B of b times f of b, which equals a times the sum over b in the support of c u B, of c u B of b times f of b, plus the sum over b in the support of c v B, of c v B of b times f of b, which equals a tau of u plus tau of v.

Hence tau is linear. Suppose that tau is a linear map from V to W such that tau of b equals f of b for all b in B. Let v belong to V and let c v B from B to F be the representation of v in terms of B. It follows from Theorem 4.1.5 that tau of v equals tau of the sum over b in the support of c v B, of c v B of b times b, which equals the sum over b in the support of c v B, of c v B of b times tau of b, which equals the sum over b in the support of c v B, of c v B of b times f of b.

Therefore, the condition tau of b equals f of b for all b in B determines the unique map tau in Hom V W. This completes the proof.
