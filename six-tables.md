# The exact answer for six balanced tables

Every participant attends one table in every round, and no pair meets twice. All six tables are occupied. Their sizes differ by at most one in each round. If fewer than six people are present, six occupied tables are impossible.

| People | Maximum rounds |
| --- | ---: |
| 6 | Unbounded |
| 7 | 21 |
| 8 | 14 |
| 9 | 12 |
| 10–12 | 11 |
| 13–14 | 9 |
| 15–18 | 8 |
| 19–24 | 7 |
| 25–31 | 6 |
| 32–34 | 4 |
| 35–36 | 3 |
| 37 or more | 1 |

## Upper bounds

For each person, write their table number in each round. Two such rows agree in at most one position. So a balanced seating with six tables is a packing array over six symbols. For each column count, Sadhu’s Table 1 gives the maximum possible row count even with unrestricted class sizes. Invert that table to get the upper bounds above. The proof for five through eight columns is a 2026 preprint. Its other entries cite earlier results. We use these bounds as published. We did not repeat the paper’s billion-node searches. [Sadhu, *Optimal Hexary Packing Arrays*, Table 1 and sections 6–7](https://arxiv.org/html/2608.01606v3)

For many rosters, simply dividing the number of available pairs by the pairs required per round gives the same upper bound. Six people can reoccupy six singleton tables indefinitely. With at least 37 people, some table contains at least seven. Two of its occupants would have to meet again in a second round at six tables.

The row for 19 answers an older question in a different vocabulary. In 2015 John McSorley reported progress on KPD(19,8), eight rounds with one quadruple and five triples. Label the six tables afresh in each round. The itineraries would be 19 rows of a hexary array with eight columns. Sadhu’s theorem gives a maximum of 18 rows, so KPD(19,8) is impossible. [McSorley’s British Combinatorial Conference abstract, printed p. 114](https://warwick.ac.uk/fac/sci/maths/research/events/2014-15/nonsymposium/25bcc/program/bcc_2015_booklet.pdf#page=116) · [Sadhu, theorem 1.1](https://arxiv.org/html/2608.01606v3#S1)

## Constructions

The upper bound allows uneven group sizes. A restriction of a packing array can leave two empty seats at one table and none at another. We checked the exact group-size multiset and full attendance in every round of each of the 30 finite schedules.

- For 7–12 people, use round-robin pairings, equitably divided among the rounds. An alternating path between an oversized and an undersized matching transfers one pair and preserves disjointness in both rounds. The remaining participants sit alone.
- For 13–15, 19 and 20 people, cyclic constructions give the required mixture of groups. The 19-person schedule has one fixed round and two sets of three rotating rounds.
- For 16–18 people, start with Sadhu’s displayed 18-row, eight-column array. Remove zero, one or two people while keeping the tables balanced.
- For 21–24, start with a seven-round 24-person design. Its three fixed people sit apart throughout, so removing any subset of those people preserves the required sizes.
- For 25–27, use our cyclic starting seatings. For 28–31, take balanced subsets of Sadhu’s 31-row array. Its six columns each already have five classes of size five and one of six.
- For 32–34, take Hill’s pair of near-orthogonal Latin squares of order six. Two ordered pairs occur twice. Delete opposite occurrences from different rows and columns. The resulting 34 rows have two classes of five and four of six in every column. Balanced subsets give 33 and 32. For 35 and 36, use the row, column and modular sum on a six-by-six grid. [Hill, *A First Course in Coding Theory*, theorem 10.15](https://sites.math.rutgers.edu/~zeilberg/akherim/RHcoding.pdf#page=132)

The classroom scheduling supplement gives five rounds for 25–27, six rounds for 19 people at six tables, and three rounds for 32–34. The comparisons concern those published entries. Several of our conclusions also follow from older designs or the November packing-array paper. The result assembled here is the complete balanced six-table spectrum with a checkable seating for every finite entry. [Miller, Valkov and Abel, Tables 3–5](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)
