---
section: proof-proposition-2-3-3
title: Proof
kind: proof
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 5fceadccfa0e44743e4d2e7600d9d0d9c81917862a92d420c6ac0ee378c9aaa7
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 35e2445cfca69274724422a547757474b575c807d72f12010fd1859590aa7857
words: 309
---

Proof. We proceed by induction on n equals the cardinality of B. If n equals zero, then B equals the empty set and I equals A. By Definition 2.3.1, we have, the sum over i in I of x i equals the sum over i in A of x i, which equals the sum over i in A of x i plus zero in M, which equals the sum over i in A of x i plus the sum over i in B of x i.

Now suppose that the statement holds for n equals k. Let I equal the disjoint union of A and B, and n equal k plus one. Choose b in B, and define B prime equal to B minus the singleton b. Since I minus the singleton b equals the disjoint union of A and B prime, and the cardinality of B prime equals k, the induction hypothesis gives, the sum over i in I minus the singleton b of x i, equals the sum over i in A of x i plus the sum over i in B prime of x i.

Therefore, by Definition 2.3.1, the induction hypothesis, and the associativity and commutativity of addition in M, the sum over i in I of x i equals x b plus the sum over i in I minus the singleton b of x i, which equals x b plus the quantity, the sum over i in A of x i plus the sum over i in B prime of x i, which equals the sum over i in A of x i plus the quantity, x b plus the sum over i in B prime of x i, which equals the sum over i in A of x i plus the sum over i in B of x i. This completes the proof.
