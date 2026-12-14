---
section: proof-theorem-4-1-10
title: Proof
kind: proof
document: 4.1 Linear Maps and Spaces of Linear Maps
url: /linear-algebra/linear-maps-and-spaces-of-linear-maps/
source: 68ecae8310ca68e096939075a29bc486aa428997de8d75da8b72e4f005c0d692
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: efe8ba4ab18ff088911b487464ea88f4458a044795a69d7b76fb8af83990d6ec
words: 304
---

Proof. The closedness of End V under multiplication follows from Proposition 4.1.9. Since composition of functions is associative, multiplication is associative. We now let rho, sigma, and tau belong to End V, and v belong to V. Since rho is linear, we have, the product rho times the quantity sigma plus tau, applied to v, equals rho of the quantity sigma of v plus tau of v, which equals rho of sigma of v plus rho of tau of v, which equals rho sigma applied to v plus rho tau applied to v, which equals the quantity rho sigma plus rho tau, applied to v.

Therefore rho times the quantity sigma plus tau equals rho sigma plus rho tau. Similarly, we have the quantity rho plus sigma, times tau, equals rho tau plus sigma tau. Therefore, multiplication is distributive. By definition 1.2.1, End V is a ring under the addition and multiplication. Furthermore, we have, the product of a sigma with tau, applied to v, equals a sigma, applied to tau of v, which equals a times sigma of tau of v, which equals a times sigma tau applied to v, which equals a times the operator sigma tau, applied to v.

Therefore the product of a sigma with tau equals a times the quantity sigma tau. In the same way, we obtain sigma times a tau equals a times the quantity sigma tau. Hence multiplication is compatible with scalar multiplication. Consequently, End V is an algebra by Definition 2.1.4. Since id V tau applied to v equals id V of tau of v, which equals tau of v, and tau id V applied to v equals tau of id V of v, which equals tau of v, the identity operator id V is the multiplicative identity of End V. This completes the proof.
