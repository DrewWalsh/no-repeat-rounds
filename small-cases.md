# Five tables of three or four

Six rounds are possible for **16 people**. The schedule in `schedules/16-5.json` has one table of four and four of three in every round. An independent checker counts 108 distinct pairs seated together. Seven rounds would require 126 pairs among 16 people, who have only 120. The published lower bound was five. [Glasgow supplement, Table 3](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)

For **17, 18 and 19 people**, the maximum at five tables is **five rounds**. Five-round examples come from the rectangular affine construction. We tested the existence of six rounds by exhaustive finite enumeration. Any longer schedule would contain six rounds.

## What the enumeration counts

Name the tables in the first round by rows and those in the second by columns. A person occupies one cell of the resulting grid. Two people in one cell would meet twice, so every occupied cell is a single person. The required table sizes give the exact row and column sums. Enumerate all zero-one grids with those sums, allowing permutations of equally sized rows or columns and interchange of the two rounds. Each retained grid represents all schedules with that first-two-round pattern.

For every grid, a possible new table contains occupied cells in distinct rows and columns. Enumerate all such tables of permitted size. Form every partition of the occupied cells into five tables of the required sizes. At each step choose a table containing the first unseated person. This lists each partition once.

Two candidate rounds are compatible precisely when their tables contain no common pair of people. A six-round schedule exists exactly when four of the candidate rounds are pairwise compatible. The final search selects candidate rounds in increasing order, eliminating every round conflicting with a selected round. It prunes only when too few candidates remain. Bit sets accelerate these operations. The standard-library implementation requires no SAT solver.

| People | Inequivalent first-two-round grids | Candidate third rounds per grid | Grids allowing four further rounds |
| --- | ---: | --- | ---: |
| 17 | 7 | 46,096 · 45,908 · 45,846 · 45,959 · 45,918 · 46,160 · 46,350 | 0 |
| 18 | 5 | 47,208 · 47,152 · 46,996 · 47,576 · 48,600 | 0 |
| 19 | 2 | 30,272 · 30,768 | 0 |

The 13-person case gives a small cross-check. Its sole grid has 56 possible third rounds. No three of them are mutually compatible, matching the independent six-letter argument.

```sh
python classify.py 13 4 5
python classify.py 17 5 6
python classify.py 18 5 6
python classify.py 19 5 6
python verify.py schedules/16-5.json
```
