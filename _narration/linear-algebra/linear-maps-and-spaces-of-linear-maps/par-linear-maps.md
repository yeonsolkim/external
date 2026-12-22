---
section: par-linear-maps
title: Linear maps
kind: paragraph
document: 4.1 Linear Maps and Spaces of Linear Maps
url: /linear-algebra/linear-maps-and-spaces-of-linear-maps/
source: bbf4e11b1037cae2cba84cd2505cb07277830645fc6e423e433bd5b8014b18f6
skeleton: 5
prompt: lecture-v5
model: gpt-5.5
generated: 2026-12-22
body: a6fba9047edb33b7d87f79ca9d58e12a4032d572c34c70e6a70fa65986df3c20
words: 242
---

Linear maps. What does it mean for a map to preserve structure? To see the idea in a simple setting, let X and Y be sets equipped with unary operations f X from X to X and f Y from Y to Y, respectively, and let phi from X to Y be a map. For x in X, consider the following square. The page shows a commutative diagram. The upper horizontal arrow and the two vertical arrows are already given. Structure preservation requires that f Y indeed send phi of x to phi of f X of x, as indicated by the lower horizontal arrow. Along the first path, we use the internal structure of X to determine which element corresponds to x and then carry that element over to Y via phi. This path therefore tells us which element must correspond to phi of x if the structure of X is to be preserved. Along the second path, we first carry x over to Y via phi and then use the internal structure of Y itself to determine which element actually corresponds to phi of x. Thus phi preserves the given structure precisely when the two paths yield the same result, that is, when we have, phi composed with f X equals f Y composed with phi. In this case, we say that phi is a homomorphism from X to Y. In particular, homomorphisms of vector spaces are called linear maps.
