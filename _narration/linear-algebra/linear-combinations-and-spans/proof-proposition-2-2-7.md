---
section: proof-proposition-2-2-7
title: Proof
kind: proof
document: 2.2 Linear Combinations and Spans
url: /linear-algebra/linear-combinations-and-spans/
source: ea19a49b0d4f892c0e7066e3f3c7b7cae51a9d87aa1d23b217300703fb351c40
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-14
body: 28ef9a0b43f54429fd4309575bbf68552ed83e0d38cebf808de2a6039b6c9223
words: 547
---

Proof. First. We proceed by induction on n equals the cardinality of I. If n equals zero, then both sides equal zero in V. Now suppose that the statement holds for n equals k. Let the cardinality of I equal k plus one, and choose i prime in I. Put I prime equals I minus the set containing i prime. By Definition 2.2.1, the induction hypothesis, and associativity and commutativity of addition, the sum over i in I of the quantity u i plus v i, equals the quantity u i prime plus v i prime, plus the sum over i in I prime of the quantity u i plus v i, which equals the quantity u i prime plus v i prime, plus the quantity, the sum over i in I prime of u i plus the sum over i in I prime of v i, which equals the quantity, u i prime plus the sum over i in I prime of u i, plus the quantity, v i prime plus the sum over i in I prime of v i, which equals the sum over i in I of u i plus the sum over i in I of v i.

Second. We proceed by induction on n equals the cardinality of I. If n equals zero, both sides equal zero in V, since a times zero in V equals zero in V. Now suppose that the statement holds for n equals k. Let the cardinality of I equal k plus one, and choose i prime in I. By Definition 2.2.1, distributivity of scalar multiplication over addition, and the induction hypothesis, a times the sum over i in I of v i, equals a times the quantity, v i prime plus the sum over i in I minus the set containing i prime of v i, which equals a times v i prime, plus a times the sum over i in I minus the set containing i prime of v i, which equals a times v i prime, plus the sum over i in I minus the set containing i prime of a times v i, which equals the sum over i in I of a times v i.

Third. We proceed by induction on n equals the cardinality of I. If n equals zero, both sides equal zero in V, since zero times v equals zero in V. Now suppose that the statement holds for n equals k. Let the cardinality of I equal k plus one, and choose i prime in I. By Definition 2.2.1, distributivity with respect to scalar addition, and the induction hypothesis, the sum over i in I of a i, all multiplied by v, equals the quantity, a i prime plus the sum over i in I minus the set containing i prime of a i, all multiplied by v, which equals a i prime times v, plus the sum over i in I minus the set containing i prime of a i, all multiplied by v, which equals a i prime times v, plus the sum over i in I minus the set containing i prime of a i times v, which equals the sum over i in I of a i times v. This completes the proof.
