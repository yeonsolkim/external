---
section: proof-proposition-2-3-2
title: Proof
kind: proof
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: c54570f957171d6ed008eca9b2cfd069f8723a32d2a551cd36a1611874b31962
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 0e7a56060a871326cc6043b39435c2ba41b3aac4c74d492293200fbdc5d6d8b7
words: 273
---

Proof. We proceed by strong induction on n equals the cardinality of I. If n equals zero, then I equals the empty set, and the recursive rules uniquely determine the sum to be zero in M. Now let n be greater than or equal to one, and suppose that the recursive rules determine a unique element of M for every family indexed by a set of cardinality less than n. Let the cardinality of I equal n. For any j in I, the induction hypothesis and closedness under addition guarantees that, x j plus the sum over i in I minus the set containing j of x i, is a well-defined element of M. It remains to show that this element is independent of the choice of j. Let j and k be in I. If j equals k, there is nothing to prove. Otherwise, define R equals I minus the set containing j and k. Since R, I minus the set containing j, and I minus the set containing k, all have cardinality less than n, their sums are uniquely determined by the induction hypothesis. Hence, by Definition 2.3.1 and associativity and commutativity of addition, x j plus the sum over i in I minus the set containing j of x i, equals x j plus the quantity x k plus the sum over i in R of x i, which equals x k plus the quantity x j plus the sum over i in R of x i, which equals x k plus the sum over i in I minus the set containing k of x i. This completes the proof.
