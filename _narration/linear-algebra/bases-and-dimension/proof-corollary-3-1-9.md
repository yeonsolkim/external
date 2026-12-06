---
section: proof-corollary-3-1-9
title: Proof
kind: proof
document: 3.1 Bases and Dimension
url: /linear-algebra/bases-and-dimension/
source: 0fe268876be0d10a7936deb4f465993586308c6c5c97d0586d282f3b1077286e
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: f9c3dea8ac99d035349b0b4d78b1880f004473b4da5167d7d40b5b19aed10a8d
words: 188
---

Proof. Let B be a finite basis for V, and let C be any basis for V. Suppose that the cardinality of C is greater than the cardinality of B. Then there exists a finite subset L contained in C such that the cardinality of L equals the cardinality of B plus one. Since L is linearly independent and B generates V, the Steinitz replacement theorem gives a subset R contained in B such that, the cardinality of R equals the cardinality of L, which equals the cardinality of B plus one, contrary to R contained in B. Hence the cardinality of C is less than or equal to the cardinality of B, and C is finite. On the other hand, since B is finite and linearly independent and C generates V, the Steinitz replacement theorem gives a subset S contained in C such that the cardinality of S equals the cardinality of B. Therefore the cardinality of B is less than or equal to the cardinality of C. Combining the two inequalities, we obtain the cardinality of B equals the cardinality of C. This completes the proof.
