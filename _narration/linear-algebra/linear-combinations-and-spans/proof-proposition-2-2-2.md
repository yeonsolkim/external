---
section: proof-proposition-2-2-2
title: Proof
kind: proof
document: 2.2 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: f0f4d4850f6933004de490698250f4867b939dcf5b00937526f98537e1676c3c
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: 8431c5622ec6c9aa66d41c96e1b702ae756a2e6eaeafa458f9a20298ca1fd433
words: 268
---

Proof. We proceed by strong induction on n equals the cardinality of I. If n equals zero, then I equals the empty set, and the recursive rules uniquely determine the sum to be zero in M. Now let n be greater than or equal to one, and suppose that the recursive rules determine a unique element of M for every family indexed by a set of cardinality less than n. Let the cardinality of I equal n. For any j in I, the induction hypothesis and closedness under addition guarantees that x j plus the sum over i in I minus the singleton j of x i is a well-defined element of M. It remains to show that this element is independent of the choice of j. Let j and k belong to I. If j equals k, there is nothing to prove. Otherwise, define R equals I minus the set containing j and k. Since R, I minus the singleton j, and I minus the singleton k all have cardinality less than n, their sums are uniquely determined by the induction hypothesis. Hence, by Definition 2.2.1 and associativity and commutativity of addition, x j plus the sum over i in I minus the singleton j of x i, equals x j plus the quantity x k plus the sum over i in R of x i, which equals x k plus the quantity x j plus the sum over i in R of x i, which equals x k plus the sum over i in I minus the singleton k of x i. This completes the proof.
