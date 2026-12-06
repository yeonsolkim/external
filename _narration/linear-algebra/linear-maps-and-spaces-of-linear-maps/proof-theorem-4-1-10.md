---
section: proof-theorem-4-1-10
title: Proof
kind: proof
document: 4.1 Linear Maps and Spaces of Linear Maps
url: /linear-algebra/linear-maps-and-spaces-of-linear-maps/
source: df57121afc1341b82c74fc0ca92404a1f6af12ab432e641c76600c23b7c5a852
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: b21f7ea9e01bcf1a5620eabf61f8e1f8aa37971ddcaadcf1d8d8d60aea422a32
words: 299
---

Proof. The closedness of End V under multiplication follows from Proposition 4.1.9. Since composition of functions is associative, multiplication is associative. We now let rho, sigma, and tau belong to End V and v belong to V. Since rho is linear, rho composed with the quantity sigma plus tau, evaluated at v, equals rho of the quantity sigma of v plus tau of v, which equals rho of sigma of v, plus rho of tau of v, which equals rho sigma, evaluated at v, plus rho tau, evaluated at v, which equals the quantity rho sigma plus rho tau, evaluated at v.

Therefore rho composed with the quantity sigma plus tau, equals rho sigma plus rho tau. Similarly, we have the quantity rho plus sigma, composed with tau, equals rho tau plus sigma tau. Therefore, multiplication is distributive. By definition 1.2.1, End V is a ring under the addition and multiplication. Furthermore, we have, the product of a sigma and tau, evaluated at v, equals a sigma, evaluated at tau of v, which equals a times sigma of tau of v, which equals a times sigma tau, evaluated at v, which equals a times the quantity sigma tau, evaluated at v.

Therefore the product of a sigma and tau equals a times the quantity sigma tau. In the same way, we obtain sigma composed with a tau, equals a times the quantity sigma tau. Hence multiplication is compatible with scalar multiplication. Consequently, End V is an algebra by Definition 2.1.7. Since id tau, evaluated at v, equals id of tau of v, which equals tau of v, and tau id, evaluated at v, equals tau of id of v, which equals tau of v, the identity operator id is the multiplicative identity of End V. This completes the proof.
