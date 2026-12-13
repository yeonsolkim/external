---
section: proof-theorem-3-2-9
title: Proof
kind: proof
document: 3.2 The Dimension Function
url: /linear-algebra/the-dimension-function/
source: 0ca8fd0de0fd74b0c62e7a98be2742bdac4dba3bb9d04b931ce6eb1c6792df55
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-13
body: 2756786d653129cc014459b4b6091db80baae127a9a6bf7c0c70eeb01965c928
words: 221
---

Proof. The empty set is a basis for the zero subspace, the set containing zero V, so rho of the set containing zero V, equals the dimension of the set containing zero V, which equals zero. Now suppose U and W belong to Sub of V and U is covered by W. Let B be a basis for U. Since B is a linearly independent subset of W, there exists a basis Gamma for W such that B is contained in Gamma by Theorem 3.1.12. Moreover, we have B is a proper subset of Gamma, since otherwise B equals Gamma so that U equals W. Suppose, for the sake of contradiction, that the cardinality of Gamma is greater than the cardinality of B plus one. Then, there exist gamma belonging to Gamma minus B, so that W prime equals the span of B union the set containing gamma, becomes a subspace satisfying U is a proper subset of W prime, which is a proper subset of W. This contradicts to our assumption that W is the immediate successor of U. It therefore follows that the cardinality of Gamma equals the cardinality of B plus one, proving rho of W equals rho of U plus one. By Definition 1.3.16, rho is the rank function on Sub of V. This completes the proof.
