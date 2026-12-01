# One table of five

Twenty-six people can meet for nine rounds at eight tables with one quintuple and seven triples in every round. The seating realizes the round count in Theorem 1.4 of *On Kirkman Packing Designs* at an order explicitly excluded from that theorem. The theorem credits the one-quintuple existence results to Cao and Zhu and to Cao and Du. The earlier packing on 26 people with **two tables of four** has a different table profile. [Theorem 1.4 and references](https://combinatorialpress.com/article/ars/Volume%20091/volume-91-paper-19.pdf#page=3) · [Cao and Du](https://doi.org/10.1016/j.disc.2003.07.009) · [Cao and Tang on two quadruples](https://www.mathpuzzle.com/MAA/54-Golf%20Tournaments/54-Extra/dmct2004.pdf#page=10)

## Eight is the maximum for 23

With 23 people and seven tables the precise maximum is eight rounds. This is a second order explicitly excepted from the existence theorem. There are 224 distinct meetings in each of the two full seatings provided here. Nine rounds would use 252 of the 253 available pairs. Everyone meets two or four others in each round, so everyone must miss an even number of people. The remaining single pair would give its endpoints odd absence degree. [First eight-round schedule](designs/one-five-23.json) · [A second seating](designs/one-five-23-alternative.json)

The two solutions are inequivalent under any renaming. In the first, exactly one person misses six others. In the second, two people do. I found both by choosing two participants and testing all subsets of the rounds in which to exchange their seats. A trade preserves every table size. The verifier then counted each pair directly from the final seating. [Itinerary trade search](pair_trades.mjs) · [Verifier](one_five.py)

## Nine rounds from three

Number the participants 1 through 26. Cycle 1 → 2 → 3 → 1, then 4 → 5 → 6 → 4, and continue through 22 → 23 → 24 → 22. People 25 and 26 stay fixed. Each line below gives one starting round. Apply the permutation once and twice to each line to obtain nine rounds in all.

| Starting round | Quintuple | Seven triples |
| --- | --- | --- |
| A | 4 6 9 11 21 | 2 3 20 · 5 15 24 · 17 19 22 · 10 18 26 · 7 13 23 · 1 8 25 · 12 14 16 |
| B | 1 13 14 17 20 | 2 4 10 · 7 9 24 · 19 23 26 · 3 12 22 · 6 16 18 · 8 11 15 · 5 21 25 |
| C | 3 6 17 23 24 | 7 16 20 · 10 19 21 · 1 5 9 · 12 18 25 · 2 8 13 · 11 14 22 · 4 15 26 |

Every round contains all 26 labels once and records 31 meetings. All 279 meetings are distinct. The 46 unacquainted pairs are the difference between 325 possible pairs and those 279 meetings. The checker takes the seating as input and expands every table before comparing the pairs. [Machine-readable starter](designs/one-five-26.json) · [Independent check](one_five.py)

## Can 26 people have a tenth round?

At n people, a round with one quintuple and (n−5)/3 triples uses n+5 pairs. A person who visits the quintuple b times in R rounds meets 2R+2b others. For even n, each person misses an odd number of people, so at least n/2 pairs stay absent. At n = 26 these counts give an upper bound of ten rounds.

A tenth round would leave exactly 15 absent pairs. Fifty large-table seats and at most two visits per person give only two possibilities. In the first, 25 people visit twice and one person never visits. The absent pairs form a five-leaf star and ten separate pairs. In the second, 24 people visit twice and two visit once. Those two each miss three people and everyone else misses one. The constructions here attain nine.

At n = 29 the pair bound gives eleven.

## Seven people who never meet

A second starter gives 35 people fourteen rounds at eleven tables. All 560 meetings are distinct. People 29 through 35 are pairwise unacquainted and meet all 28 people outside their group. This follows directly from the two starting rounds in the file. In fourteen rounds each of the seven visits only triples. The other fourteen absent pairs are between members of the 28-person group. Pair counting bounds the number of rounds by fourteen. The 35-person existence result is already included in the published theorem. [35-person starter](designs/one-five-35.json) · [Published existence result](https://combinatorialpress.com/article/ars/Volume%20091/volume-91-paper-19.pdf#page=3)

The seven distinguished people can be kept apart in an infinite family. Take a Kirkman frame with u groups of 28. Between different groups it schedules each pair once in a triple, in partial rounds that each omit one group. Fourteen partial rounds omit each group. Add the same seven new people throughout. In the fourteen rounds missing each group, fill its 28 seats and the seven new seats from the 35-person starter. Pairs across groups come from the frame, pairs within a group from its copy, and every new–old pair belongs to exactly one copy. The result has 28u+7 people, one quintuple in every round, and 14u rounds. Stinson’s frame theorem supplies the frames for u = 4, 7, 10, … . The ordinary pair bound gives exactly 14u rounds for all these sizes. [Frame existence, Theorem 2.1](https://www.mathpuzzle.com/MAA/54-Golf%20Tournaments/54-Extra/dmct2004.pdf#page=2)

## Reproduce

Run the following command from the repository root.

```sh
python one_five.py
```
