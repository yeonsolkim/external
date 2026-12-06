---
section: proof-theorem-2-3-4
title: Proof
kind: proof
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: c09ce5816c9ff6dd066cd127fb976bd9fda9f2a9c70045cb569f49857ff2b103
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 4f85edcdb08e4ba0f32a170c327f79254522adb081475413c2ce4ccd31ca6ae8
words: 230
---

Proof. We proceed by induction on n equals the cardinality of J. If n equals zero, then I equals J equals the empty set, so both sides equal zero in M. Now suppose that the statement holds for n equals k. Let the cardinality of J equal k plus one and choose j prime in J. Define I prime equals I set minus f inverse of the singleton j prime and J prime equals J set minus the singleton j prime, and let g from I prime to J prime be the restriction of f to I prime. Then, by Proposition 2.3.3, we have, the sum over i in I of x i, equals the sum over i in f inverse of j prime of x i, plus the sum over i in I prime of x i.

Since the cardinality of J prime equals k, by the induction hypothesis and Definition 2.3.1, we have, the sum over i in I of x i, equals the sum over i in f inverse of j prime of x i, plus the sum over j in J prime of the quantity the sum over i in g inverse of the singleton j of x i, which equals the sum over j in J of the quantity the sum over i in f inverse of j of x i. This completes the proof.
