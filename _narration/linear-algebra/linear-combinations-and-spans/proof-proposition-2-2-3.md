---
section: proof-proposition-2-2-3
title: Proof
kind: proof
document: 2.2 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: abdd07a3ecfa60e59de4e52a3ad54278de4797a533c758260aafadc8a2ebb69e
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: f6f78491fd064b970ef045a0ad45a8f61e5f3e0d36b252c6a706ac436722149c
words: 302
---

Proof. We proceed by induction on n equals the cardinality of B. If n equals zero, then B equals the empty set and I equals A. By Definition 2.2.1, we have, the sum, over i in I, of x i equals the sum, over i in A, of x i, which equals the sum, over i in A, of x i, plus zero in M, which equals the sum, over i in A, of x i, plus the sum, over i in B, of x i.

Now suppose that the statement holds for n equals k. Let I equals A disjoint union B, and n equals k plus one. Choose b in B, and define B prime equals B minus the singleton b. Since I minus the singleton b equals A disjoint union B prime and the cardinality of B prime equals k, the induction hypothesis gives, the sum, over i in I minus the singleton b, of x i equals the sum, over i in A, of x i, plus the sum, over i in B prime, of x i.

Therefore, by Definition 2.2.1, the induction hypothesis, and the associativity and commutativity of addition in M, the sum, over i in I, of x i equals x b plus the sum, over i in I minus the singleton b, of x i, which equals x b plus the quantity, the sum, over i in A, of x i, plus the sum, over i in B prime, of x i, which equals the sum, over i in A, of x i, plus the quantity, x b plus the sum, over i in B prime, of x i, which equals the sum, over i in A, of x i, plus the sum, over i in B, of x i. This completes the proof.
