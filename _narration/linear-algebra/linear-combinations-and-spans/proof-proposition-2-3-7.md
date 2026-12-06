---
section: proof-proposition-2-3-7
title: Proof
kind: proof
document: 2.3 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: 0f0b160dbe3449594b7596252c569cab49a566de9baaf2fbcaaefedaf5df921d
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 55fe7897b456584066df6def9aff5a6d70166e9031f50ce08bf150b5a11c2994
words: 557
---

Proof.

One. We proceed by induction on n equals the cardinality of I. If n equals zero, then both sides equal zero in V. Now suppose that the statement holds for n equals k. Let the cardinality of I equal k plus one, and choose i prime in I. Put I prime equals I set minus the singleton i prime. By Definition 2.3.1, the induction hypothesis, and associativity and commutativity of addition, the sum, over i in I, of the quantity u i plus v i, equals the quantity u i prime plus v i prime, plus the sum, over i in I prime, of the quantity u i plus v i, which equals the quantity u i prime plus v i prime, plus the quantity formed by the sum, over i in I prime, of u i, plus the sum, over i in I prime, of v i, which equals the quantity formed by u i prime plus the sum, over i in I prime, of u i, plus the quantity formed by v i prime plus the sum, over i in I prime, of v i, which equals the sum, over i in I, of u i, plus the sum, over i in I, of v i.

Two. We proceed by induction on n equals the cardinality of I. If n equals zero, both sides equal zero in V, since a times zero in V equals zero in V. Now suppose that the statement holds for n equals k. Let the cardinality of I equal k plus one, and choose i prime in I. By Definition 2.3.1, distributivity of scalar multiplication over addition, and the induction hypothesis, a times the sum, over i in I, of v i, equals a times the quantity formed by v i prime plus the sum, over i in I set minus the singleton i prime, of v i, which equals a times v i prime plus a times the sum, over i in I set minus the singleton i prime, of v i, which equals a times v i prime plus the sum, over i in I set minus the singleton i prime, of a times v i, which equals the sum, over i in I, of a times v i.

Three. We proceed by induction on n equals the cardinality of I. If n equals zero, both sides equal zero in V, since zero times v equals zero in V. Now suppose that the statement holds for n equals k. Let the cardinality of I equal k plus one, and choose i prime in I. By Definition 2.3.1, distributivity with respect to scalar addition, and the induction hypothesis, the sum, over i in I, of a i, all multiplied by v, equals the quantity formed by a i prime plus the sum, over i in I set minus the singleton i prime, of a i, all multiplied by v, which equals a i prime times v plus the sum, over i in I set minus the singleton i prime, of a i, all multiplied by v, which equals a i prime times v plus the sum, over i in I set minus the singleton i prime, of a i times v, which equals the sum, over i in I, of a i times v. This completes the proof.
