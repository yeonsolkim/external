---
section: proof-theorem-2-2-4
title: Proof
kind: proof
document: 2.2 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 85619b1db47d500b2675421f164eb1873a484ddccef253fd293bc172071dd30d
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: 8b4d3621fa633cbfb69bfa10885835c8b3a14fccabec6ea0c47fb4d78223b6d3
words: 226
---

Proof. We proceed by induction on n equals the cardinality of J. If n equals zero, then I equals J equals the empty set, so both sides equal zero in M. Now suppose that the statement holds for n equals k. Let the cardinality of J equal k plus one and choose j prime in J. Define I prime equals I set minus f inverse of the singleton j prime and J prime equals J set minus the singleton j prime, and let g from I prime to J prime be the restriction of f to I prime. Then, by Proposition 2.2.3, the sum, over i in I, of x i, equals the sum, over i in f inverse of j prime, of x i, plus the sum, over i in I prime, of x i.

Since the cardinality of J prime equals k, by the induction hypothesis and Definition 2.2.1, the sum, over i in I, of x i, equals the sum, over i in f inverse of j prime, of x i, plus the sum, over j in J prime, of the quantity, the sum, over i in g inverse of the singleton j, of x i, which equals the sum, over j in J, of the quantity, the sum, over i in f inverse of j, of x i. This completes the proof.
