---
section: proof-proposition-3-1-10
title: Proof
kind: proof
document: 3.1 Convergent Sequences
url: /mathematical-analysis/convergent-sequences/
source: d51ae3f6d0db8601759082bc5f8a09a482c35bdde4a7109e810648a24926bed6
skeleton: 4
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-06
body: 0666cad903c7c591164292f15988c03e35c91c7e5b2354884ad1764546c15613
words: 694
---

Proof.

Part one. Let epsilon greater than zero be given. The Archimedean property of R guarantees the existence of n naught in the positive integers such that n naught is greater than the quantity one over epsilon, to the power one over a. Then, n greater than or equal to n naught implies one over n to the a, is less than epsilon. Since epsilon greater than zero was arbitrary, one over n to the a tends to zero.

Part two. If a equals one then it is trivial. Suppose a is greater than one and let the n-th root of a equal one plus delta n, so that delta n is greater than zero. Then we have, the quantity one plus delta n, to the n, equals a. Since one plus n times delta n, is less than or equal to the quantity one plus delta n, to the n, by the binomial theorem, it follows that one plus n times delta n, is less than or equal to a. Therefore, delta n is less than or equal to the quantity a minus one, over n, and thus delta n tends to zero by Lemma 3.1.9. This proves the limit as n goes to infinity of the n-th root of a is one. Since the n-th root of a times the n-th root of one over a, equals one, we have, the limit as n goes to infinity of the n-th root of the quantity one over a, equals the limit as n goes to infinity of one over the n-th root of a, which equals one over the limit as n goes to infinity of the n-th root of a, which equals one. This shows that part two holds as well when a is less than one.

Part three. Let the n-th root of n equal one plus delta n, so that delta n is greater than zero for n greater than or equal to two. Then we have, the quantity one plus delta n, to the n, equals n. If n is greater than or equal to two, then n times the quantity n minus one, all over two, times delta n squared, is less than the quantity one plus delta n, to the n, by the binomial theorem. It follows that n times the quantity n minus one, all over two, times delta n squared, is less than n. Thus we have, zero is less than delta n, which is less than the square root of the quantity two over n minus one. Hence delta n tends to zero, by Lemma 3.1.9. Consequently, the n-th root of n tends to one.

Part four. Let k be an integer such that k is greater than b and k is greater than zero. If n is greater than two k, then, by the binomial theorem, the quantity one plus a, to the n, is greater than n choose k times a to the k, which equals n times the quantity n minus one, and so on, down to the quantity n minus k plus one, all over k factorial, times a to the k, which is greater than n to the k, over the product of two to the k and k factorial, times a to the k. It follows that zero is less than n to the b, over the quantity one plus a, to the n, which is less than the product of two to the k and k factorial, over the product of a to the k and n to the power k minus b. Since we have, the product of two to the k and k factorial, over the product of a to the k and n to the power k minus b, tends to zero, by part one, Lemma 3.1.9 now gives n to the b, over the quantity one plus a, to the n, tends to zero.

Part five. If a equals zero it is trivial. If zero is less than the absolute value of a, which is less than one, then taking b equals zero in part four shows part five. This completes the proof.
