---
section: proof-theorem-3-2-9
title: Proof
kind: proof
document: 3.2 The Dimension Function
url: /linear-algebra/the-dimension-function/
source: 5f0df248a0ff312642d2a19d2b02edc1975c369c0825d546b32427be1880e8f7
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-07
body: b09a1414286bfde6b9820bd3ea732a8d1fe69d4de90b12a1e6e95f6109517b9b
words: 204
---

Proof. The empty set is a basis for the zero subspace, so rho of the zero subspace equals dimension of the zero subspace equals zero. Now suppose U and W belong to Sub V and U is covered by W. Let B be a basis for U. Since B is a linearly independent subset of W, there exists a basis C for W such that B is contained in C by Theorem 3.1.13. Moreover, we have B is properly contained in C, since otherwise B equals C so that U equals W. Suppose, for the sake of contradiction, that the cardinality of C is greater than the cardinality of B plus one. Then, there exist c belongs to C minus B, so that W prime equals the span of B union the singleton c becomes a subspace satisfying U is properly contained in W prime, which is properly contained in W. This contradicts to our assumption that W is the immediate successor of U. It therefore follows that the cardinality of C equals the cardinality of B plus one, proving rho of W equals rho of U plus one. By Definition 1.3.16, rho is the rank function on Sub V. This completes the proof.
