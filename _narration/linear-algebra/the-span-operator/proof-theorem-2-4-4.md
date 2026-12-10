---
section: proof-theorem-2-4-4
title: Proof
kind: proof
document: 2.4 The Span Operator
url: /linear-algebra/the-span-operator/
source: 386ac361204147d62c8ff9507952b6521d8c5c59660c456df9c091d70c99f637
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 7d30d06e909664feda19dce16b3a532c0fd7a12df7492d38b2f30e4c7daf5b0c
words: 216
---

Proof. Suppose c l is a closure operator on X. Since c l is monotone and idempotent, if S is contained in the closure of T, then the closure of S is contained in the closure of the closure of T, which equals the closure of T. Since c l is extensive, if the closure of S is contained in the closure of T, then S is contained in the closure of S, which is contained in the closure of T. Conversely, suppose star holds for any S and T contained in X. Since the closure of S is contained in the closure of S, we have S is contained in the closure of S; hence c l is extensive. Since c l is extensive, if S is contained in T, then S is contained in the closure of T. Then the closure of S is contained in the closure of T follows from star; c l is monotone. The inclusion the closure of the closure of S is contained in the closure of S follows from the closure of S being contained in the closure of S by star. Since extensivity gives the reverse inclusion, the closure of the closure of S equals the closure of S; c l is idempotent. This completes the proof.
