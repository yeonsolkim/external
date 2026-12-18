---
section: par-linear-maps
title: Linear maps
kind: paragraph
document: 4.1 Linear Maps and Spaces of Linear Maps
url: /linear-algebra/linear-maps-and-spaces-of-linear-maps/
source: 17182c2ebe29af610ca73aafe9e1f1d160927ed314aa4e0c0e87e35f2f94d8fb
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-18
body: 3d44c474f144012bb5c436897c8162e56c005d04920b1de8d60d5c8d5751518b
words: 242
---

Linear maps. What does it mean for a map to preserve structure? To see the idea in a simple setting, let X and Y be sets equipped with unary operations f X from X to X and f Y from Y to Y, respectively, and let phi from X to Y be a map. For x in X, consider the following square.

The page shows a commutative diagram.

The upper horizontal arrow and the two vertical arrows are already given. Structure preservation requires that f Y indeed send phi of x to phi of f X of x, as indicated by the lower horizontal arrow. Along the first path, we use the internal structure of X to determine which element corresponds to x and then carry that element over to Y via phi. This path therefore tells us which element must correspond to phi of x if the structure of X is to be preserved. Along the second path, we first carry x over to Y via phi and then use the internal structure of Y itself to determine which element actually corresponds to phi of x. Thus phi preserves the given structure precisely when the two paths yield the same result, that is, when we have, phi composed with f X, equals f Y composed with phi.

In this case, we say that phi is a homomorphism from X to Y. In particular, homomorphisms of vector spaces are called linear maps.
