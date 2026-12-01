# When everyone would miss exactly one person

**Forty-two people at seven tables of six can have exactly seven rounds. Seventy-two at nine tables of eight can have exactly nine. One hundred and ten at eleven tables of ten can have exactly eleven.** The published comparison gives a construction one round below the counting bound in each case. The argument below excludes that extra round, without any symmetry assumption on the seating. It uses the classification of graphs with smallest eigenvalue at least minus two. [Published comparison tables](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf) · [Cameron, Goethals, Seidel and Shult](https://research-portal.st-andrews.ac.uk/en/publications/line-graphs-root-systems-and-elliptic-geometry/)

The permutation structure reached below is the sharply deranged family studied by Adriaensen, Bamberg and Williford in November 2026. Payne obtained corresponding arithmetic exclusions for regular antipodal planes in 1972. The path from the **unlabeled seating** to that structure uses the spectrum of the table graph. The determinant calculation here supplies a direct derivation in terms of pairs of people. A second consequence from the literature settles 56 people at eight tables. [Antipodal connection and attribution](antipodal.md) · [Adriaensen, Bamberg and Williford](https://arxiv.org/abs/2611.17855)

**Theorem.** Let `q ≥ 6`. Seat `q(q−1)` people at `q` tables of `q−1` in every round. Put `e = (q−1)(q−2)/2`. If `q+1` rounds exist, both `(q+1)^e` and `(q−1)^(e+1)` are perfect squares. In particular, for `q ≡ 0,3 (mod 4)` the number `q+1` must be a square. For `q ≡ 1,2 (mod 4)` the number `q−1` must be a square.

The elementary pair bound is `q+1`. When `q` is a prime power, `q` rounds are available by taking the nonvertical lines on `q−1` columns of the affine plane over the field with `q` elements. Thus a failed square condition gives the exact answer for every such prime power. For example, every prime congruent to 3 modulo 4 and greater than 3 has a nonsquare successor, because a prime of the form `s²−1` can only be 3.

## From the seating to a graph on tables

Assume an extra round exists. Each person meets `(q+1)(q−2) = q(q−1)−2` other people. They miss exactly one person, and the absent partners form a perfect matching. Let `P` be its permutation matrix. Let `B` be the zero-one matrix whose rows are people and whose columns are the `q(q+1)` different tables across all rounds. A person marks one table in each round.

In the following formulas `I` is an identity matrix and `J` an all-ones matrix of the indicated shape. Counting common tables of two people gives

```text
BBᵀ = qI + J − P.
```

Define a graph on the tables. Join two tables from *different* rounds when they share no one. Between two rounds this graph is a perfect matching. Each table has `q−1` people and meets exactly `q−1` different tables in the other round. Let `M` be the adjacency matrix and let `C` mark pairs of tables in the same round, including the diagonal. Then

```text
BᵀB = (q−1)I + J − C − M.
```

On vectors that are constant within each round, `M` acts as the adjacency matrix of the complete graph on `q+1` vertices, with eigenvalues `q` once and `−1` with multiplicity `q`. On the orthogonal complement, both `C` and `J` vanish. There `M = (q−1)I − BᵀB`.

Write `v = q(q−1)`. On the person vectors of total sum zero, `BBᵀ` has eigenvalue `q+1` on the vectors reversing sign between absent partners (dimension `v/2`), and `q−1` on the vectors constant on partners with total sum zero (dimension `v/2−1`). Multiplication by `Bᵀ` takes these spaces into vectors whose sum in each round is zero. They supply all positive eigenvalues of `BᵀB` on that space. The remaining `q` eigenvalues there are zero. In particular the table graph is connected because its degree `q` is a simple eigenvalue. Its least eigenvalue is `−2` with multiplicity `v/2`, and `rank(M+2I) = q(q+3)/2`.

## Identifying the table graph

The table graph has more than 36 vertices. The theorem of Cameron, Goethals, Seidel and Shult makes it a generalized line graph. A connected regular generalized line graph is an ordinary line graph or a cocktail-party graph. One can see this directly in the generalized line graph construction. If a cocktail-party part is attached at a vertex of a root graph with an incident edge, the vertex representing that edge has larger degree than a vertex of the attached part. A connected regular graph with such a part must consist solely of that part. A cocktail-party graph of degree `q` has only `q+2` vertices, so our graph is the line graph of a connected simple graph `H`. [Original classification](https://doi.org/10.1016/0021-8693(76)90162-9) · [Statement with the 36-vertex threshold, theorem 3.19](https://mkwn.github.io/EMGDS.pdf#page=10)

The graph `H` has `q(q+1)` edges. At the ends of each edge its vertex degrees sum to `q+2`. Along a path the degrees therefore alternate. The unsigned vertex–edge incidence matrix `R` satisfies `RᵀR = M+2I`. Its rank is the number of vertices in the nonbipartite case and one fewer in the bipartite case. Indeed, a vector in the left kernel has opposite values at the ends of every edge.

An odd cycle would force all degrees to equal `(q+2)/2`. The edge count and the rank would then require `8(q+1) = (q+2)(q+3)`, impossible for `q ≥ 6`. Hence `H` is bipartite with degrees `a,b` on its two sides. The vertex count is both `q(q+1)(1/a+1/b)` and `q(q+3)/2 + 1`. With `a+b = q+2` this gives `ab = 2q`, so the degrees are 2 and `q`.

The table graph consequently has `q+1` disjoint cliques of size `q`, one for each degree-`q` vertex of `H`. Each table also has one neighbor outside its clique. Color each table by its round. Its neighbors include exactly one table of each other color. Each clique omits one color, and the outside neighbor of every member has that omitted color. Two cliques cannot be joined twice, since that would require the same color twice in one clique. Therefore each pair of cliques is joined exactly once. Their omitted colors are all different, since joined cliques must have different omissions.

Label the cliques by the round colors they omit. Denote a table of color `b` in clique `a` by the directed edge `b → a` on these `q+1` labels. Every non-loop edge occurs once. Two tables in different rounds fail to meet precisely when their directed edges have the same head or are reversals.

## Why absent partners reverse every arrow

A person's table choices use every tail once. They cannot repeat a head and cannot use two reversed edges. They therefore describe a permutation `f` of the labels with no cycles of length one or two. Denote its arc-incidence row by `b_f`. Let `C_t,C_h` mark the same tail or the same head, and let `T` reverse the directed edges. The table intersections now read

```text
BᵀB = qI + J − C_t − C_h − T.
```

The row `b_f` uses each head and tail exactly once, so `b_f BᵀB = q b_f + (q−1)1 − b_(f inverse)`. Multiplying the earlier identity for `BBᵀ` by `B` gives the same row as `q b_f + (q−1)1 − b_(absent partner)`. Thus the absent partner is exactly the inverse permutation.

## Two square integer matrices

Pair each permutation with its inverse and choose one orientation from each pair. There are `m = q(q−1)/2` pairs. Delete a distinguished label and keep the `m` undirected edges among the other `q` labels. Form two square integer matrices with rows indexed by permutation pairs and columns by these edges. The unsigned matrix `U` marks whether the edge occurs. The signed matrix `W` uses `+1` or `−1` for its direction relative to a fixed orientation on the complete graph, and zero for an absent edge. Reversing the choice for a row changes its sign in `W`.

Each edge occurs in `q−1` rows. Two incident edges occur together in exactly one row, since their two coherent orientations make mutually reversed directed paths. Two disjoint edges occur together in exactly two rows, since all four choices of directions occur once and form two reversal pairs. Their signed inner products cancel. These counts use the fact that all compatible pairs of directed tables share exactly one person.

Let `D` and `E` be the signed and unsigned vertex–edge incidence matrices of the complete graph on the remaining `q` labels. The preceding counts, including the signs on coherent paths, give

```text
WᵀW = (q+1)I − DᵀD
UᵀU = (q−1)I + 2J − EᵀE.
```

Since `DDᵀ = qI−J`, the first Gram matrix has eigenvalues 1 with multiplicity `q−1` and `q+1` with multiplicity `m−q+1`. Since `EEᵀ = (q−2)I+J`, the second has eigenvalue `(q−1)²` on the constant vector, 1 with multiplicity `q−1`, and `q−1` with multiplicity `m−q`. Their determinants are

```text
det(W)² = (q+1)^(m−q+1)
det(U)² = (q−1)^(m−q+2).
```

Both are squares of integers. As `m−q+1 = e`, this proves the theorem. For 42 people, the first proposed square is `8^15 = 2^45`. For 72 people, the second is `8^29`. For 110 people, the first is `12^45`. All three fail.

The accompanying check builds the Gram entries directly from pairs of edges and obtains the two determinants by exact integer elimination. As a positive control it constructs the six directed four-cycles on four labels, verifies their actual four-round seating, finds every person's absent partner, and compares both integer table matrices against the formulas. The graph classification is the external theorem used in the proof. [Arithmetic and positive control](perfect_matching.py) · [42-person schedule](schedules/42-7.json) · [72-person schedule](schedules/72-9.json) · [110-person schedule](schedules/110-11.json)
