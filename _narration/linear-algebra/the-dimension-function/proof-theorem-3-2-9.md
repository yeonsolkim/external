---
section: proof-theorem-3-2-9
title: Proof
kind: proof
document: 3.2 The Dimension Function
url: /linear-algebra/the-dimension-function/
source: ad4e37bb09155fd71911c4f37ea16c182f8357c35be725cd7f02601b755d2f5e
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-09
body: 56d16579865c0fa83663d932815b065c459123e831fecc7376c5d06d12cf6d32
words: 212
---

Proof. The empty set is a basis for the zero subspace, so rho of the zero subspace equals the dimension of the zero subspace, which equals zero. Now suppose U and W belong to Sub of V and U is covered by W. Let B be a basis for U. Since B is a linearly independent subset of W, there exists a basis Gamma for W such that B is contained in Gamma by Theorem 3.1.13. Moreover, we have B is a proper subset of Gamma, since otherwise B equals Gamma so that U equals W. Suppose, for the sake of contradiction, that the cardinality of Gamma is greater than the cardinality of B plus one. Then, there exist gamma belonging to Gamma minus B, so that W prime equals the span of B union the set containing gamma becomes a subspace satisfying U is a proper subset of W prime, which is a proper subset of W. This contradicts to our assumption that W is the immediate successor of U. It therefore follows that the cardinality of Gamma equals the cardinality of B plus one, proving rho of W equals rho of U plus one. By Definition 1.3.16, rho is the rank function on Sub of V. This completes the proof.
