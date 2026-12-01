# Two or more empty seats

**Theorem.** Take `q ≥ 3` tables and `q² − h` people, where `2 ≤ h < q`. In every round use `h` tables of size `q−1` and `q−h` tables of size `q`. At most **q rounds** are possible. If q is a prime power, the maximum is exactly q.

For example, 57 through 62 people at eight tables have a maximum of eight rounds. For 63 people a ninth round works. At nine tables, 73 through 79 people have a maximum of nine rounds, and 80 can have ten. The [earlier divisibility test](full-tables.md) left 57, 59 and 74 undecided. This argument covers every table count and uses only pair counting for the upper bound.

## The table each group misses

A full table of q people sends one person to each of the q tables in every other round. A person outside that first table meets one of its occupants in every subsequent round. There can therefore be at most q subsequent rounds. Suppose that all q subsequent rounds exist, giving q+1 in total.

Call people who never meet **absent partners**. Put `t = q+1−h`. A person who attends f full tables meets `(q+1)(q−2)+f` others, so has `t−f` absent partners. Fix a small table S. Its q−1 people attend a total of `q(q−h)` full tables over the other q rounds, counting one intersection with each full table. The total number of absent partnerships from S to people outside S is therefore

```text
(q−1)t − q(q−h) = q−t.
```

Make a graph whose vertices are the small tables in all rounds. Join two vertices if their tables belong to different rounds and have nobody in common. S has one neighbor in each other round. Its q−1 people occupy q−1 different tables and the one remaining table must be small. Between any two rounds these missing-table assignments are a matching.

Two nonadjacent vertices have at most one common neighbor. If they belong to the same round, the matching property gives none. Otherwise their tables S and T share exactly one person. In each of the other q−1 rounds, their common person occupies one table. The remaining members of S and T produce q−3 cross meetings, or q−2 if the two tables miss the same table in that round. There are only `(q−2)²` possible cross pairs between these remaining members, and

```text
(q−2)² − (q−1)(q−3) = 1.
```

It follows that the neighbors of S split into disjoint cliques, sets of pairwise adjacent vertices. Indeed, if two neighbors were connected by a two-edge path inside the neighborhood and were nonadjacent, they would have both S and the middle vertex as common neighbors. Write `a₁, …, a_m` for the clique sizes. Their sum is q.

## Two counts of the same missing pairs

Consider a neighbor T of S in a clique of size a. These tables are disjoint. In each of the other q−1 rounds there are q−2 cross meetings between their occupants, with one extra exactly when they miss the same table. S and T have a−1 common neighbors. The number of absent pairs between their occupants is

```text
(q−1)² − (q−1)(q−2) − (a−1) = q−a.
```

S has only q−t absent partnerships in total, so every clique size satisfies `a ≥ t`. Sum the cross-table counts over all neighbors of S. The result is `D = Σ aᵢ(q−aᵢ)`.

Count D again from the other end of a partnership. For a person x outside S, let k be the number of people at S whom x never meets. In the q rounds after setting aside S’s own round, x meets q−1−k different members of S. In the remaining k+1 rounds x sits at the unique table disjoint from S. Thus x contributes `k(k+1)` to D. Since every person has at most t absent partners and the sum of k is q−t,

```text
0 < D = Σ k(k+1) ≤ (t+1)(q−t).
```

The strict positivity forces at least two cliques. Choose any one of size a. Both a and q−a are at least t. Counting ordered pairs of neighbors across this split gives

```text
D ≥ 2a(q−a) ≥ 2t(q−t).
```

The last inequality is equivalent to `(a−t)(q−t−a) ≥ 0`. The lower bound exceeds the upper bound because `t > 1` and `q−t > 0`. This proves the exclusion.

## Attainment and the two boundaries

For a prime-power q, take all q² points of the affine plane over the field of order q. Remove h points from one vertical line. Use the nonvertical lines of each of the q possible slopes as a round. Each such line loses at most one person and no pair meets twice. With just one point removed, the vertical direction is balanced too, giving q+1 rounds. [Finite-field construction](construct.py)

With h=q, every table has size q−1. The counting identities still apply with t=1. Now both bounds equal `2(q−1)`. Equality forces the neighbors of every table to form a clique of size q−1 and one isolated vertex, for q ≥ 3. To see this, merging any two parts strictly reduces D, so three parts cannot attain the two-part minimum. With two parts, `a(q−a)=q−1` forces sizes 1 and q−1. Consequently each table belongs to a unique clique of q tables and has one additional neighbor. This gives the table structure in the [absent-partner theorem](perfect-matching.md) without a graph-classification assumption.

The six-person, three-table, four-round schedule realizes the equality case. A direct checker rebuilds every cross-table count from the actual names, checks the one-empty-seat boundary on several finite fields and enumerates all possible neighborhood partitions for the first thirty table counts. [Independent check](empty_seats.py)

The scheduling definition and comparison instances come from Miller, Valkov and Abel. The universal upper bound here is a proof for balanced table sizes. The supplement reports a selected range of group sizes and does not tabulate every example above. [Paper](https://doi.org/10.3390/sym18020269) · [Supplement](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)
