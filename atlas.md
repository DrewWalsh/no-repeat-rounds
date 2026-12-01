# The exact answer with two through six tables

Each person attends every round. All tables are occupied and their sizes differ by at most one. Each unordered pair of people can sit together at most once. For each table count below, the displayed numbers proceed in order of increasing roster size. The six-table results have their own construction and source notes. [Six tables](six-tables.md)

| Tables | Roster sizes | Maximum rounds, in roster order |
| ---: | --- | --- |
| 2 | 3–4 | 3, 3 |
| 3 | 4–9 | 6, 5, 5, 3, 4, 4 |
| 4 | 5–16 | 10, 7, 7, 7, 6, 5, 4, 4, 4, 4, 5, 5 |
| 5 | 6–15 | 15, 10, 9, 9, 9, 7, 7, 7, 7, 7 |
| 5 | 16–25 | 6, 5, 5, 5, 5, 5, 5, 5, 6, 6 |
| 6 | 7–18 | 21, 14, 12, 11, 11, 11, 9, 9, 8, 8, 8, 8 |
| 6 | 19–30 | 7, 7, 7, 7, 7, 7, 6, 6, 6, 6, 6, 6 |
| 6 | 31–36 | 6, 4, 4, 4, 3, 3 |

With exactly as many people as tables, every group is a singleton and arbitrarily many rounds are possible. With more people than the square of the table count, the largest table has more occupants than there are tables in the next round. A pair must repeat immediately. Fewer people than tables cannot fill them.

## Why the numbers are exact

Every finite entry in the table has a machine-readable seating. For most entries, the number of pairs used per round rules out an additional round. For singleton and pair groups the number of rounds at this bound is obtained by equalizing the sizes of round-robin matchings. For groups nearer the table count, a divisibility obstruction, finite grid enumerations and packing-array bounds settle the cases that counting alone leaves open. [Schedules](schedules) · [Full-table argument](full-tables.md) · [Five-table enumeration](small-cases.md) · [Thirteen at four tables](thirteen.md)

For 11 people at four tables, a hypothetical five-round schedule has two possible first-two-round grids up to relabeling. They admit 154 and 148 candidate third rounds. Neither contains three mutually compatible further rounds. At 12 people there is one grid with 56 candidates, giving the same exclusion. Four-round seatings exist for both. The 12-person optimum also appears in the published comparison. [Enumeration](classify.py) · [Miller, Valkov and Abel, Table 3](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)

Thirteen people at five tables can achieve seven rounds. There are three triples and two pairs each round. The schedule uses 77 of the 78 possible pairs. At four tables, the same 13 people can achieve only four rounds. [Seven-round seating](schedules/13-5.json) · [Four-round seating](schedules/13-4.json)
