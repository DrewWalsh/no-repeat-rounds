# Four chairs for one

**Twenty-five people can meet nine times at seven tables of three or four. Nine is the maximum.** Each round has four tables of four and three tables of three, so it consumes 33 pairs. Ten rounds require 330 pairs. The room has only 300. [Full nine-round seating](schedules/25-7.json)

The nine rounds use 297 distinct pairs. In the numbered witness, people 1 through 24 all meet each other. Person 25 meets all of them except 5, 10 and 22. The three missing edges share a single endpoint.

## Reconstruct the seating

Start with resolution R3 of the 28-point unitals in Figure 1 of Kaski and Östergård. Its nine rounds place 28 people at seven tables of four, and each pair meets exactly once. Their classification finds seven inequivalent resolutions. A resolution specifies both the blocks and their division into rounds. [Kaski and Östergård, 2009](https://doi.org/10.2478/s12175-009-0113-8) · [Numerical arrays from Figure 1](designs/unitals28.json)

Number the 28 rows of R3 from 1 to 28 and the seven table symbols from 0 to 6, as in the paper. Remove rows **1, 2, 25 and 27**. Keep the surviving rows in their original order and append one new row:

```text
0 6 0 1 5 1 0 1 4
```

Each old pair among the four removed people met once. Their six meetings occur in six different rounds. Each leaves a table with two people. The newcomer sits at all six such tables and at one three-person table in each of the three remaining rounds. Their 21 partners are distinct. The other 24 people keep their original appointments. [Direct construction](construct.py)

## Why the third design mattered

I tried all 20,475 choices of four participants in each of the seven published resolutions. A table losing three people cannot recover to size three with a single newcomer. Excluding all such cases left 14,364 choices per resolution. For each surviving choice the six two-person tables were compulsory. The search tried every eligible table for the other three rounds until it found a seating or exhausted the choices.

Exactly **24 choices in R3** admit at least one replacement. None of the other six resolutions permits this four-for-one exchange. This count concerns choices of four rows in the published labeled data. It does not count isomorphism classes of 25-person schedules. [Exchange enumeration](unital_exchange.py)

```sh
python unital_exchange.py designs/unitals28.json 25 --all
python verify.py schedules/25-7.json
```

## Keeping exactly three absent pairs as the room grows

For every `u = 4ᵐ`, m ≥ 1, there is a seating on **28u−3 people at 7u tables** with exactly **(28u−1)/3 rounds**. Every round has three tables of three and all remaining tables have four people. The same three pairs are absent throughout the family. The construction gives 37 rounds for 109 people, 149 for 445 people, and continues indefinitely. [109-person schedule](schedules/109-28.json) · [Construction and verification](inflate.py)

Think of u separate rooms. One uses the 25-person schedule above. Each of the other rooms uses a complete 28-person resolution. Run their nine internal rounds simultaneously. All pairs from the same room have now met, except for the three absent pairs.

Give each room 28 numbered positions, with three positions unused in the first room. Identify the rooms with the points of the m-dimensional affine space over the four-element field. In each parallel class of lines the rooms come in fours. Any two rooms occur on a common line exactly once. There are (u−1)/3 parallel classes.

For four rooms on one line, label the positions of each with the 28 elements of the product of the four- and seven-element fields. Choose four multipliers whose first coordinates are distinct and whose second coordinates are distinct, for example (0,0), (1,1), (ω,2) and (ω+1,3), where ω is a root of x²+x+1. For each of the 28 elements a, make one round. A table indexed by b takes position b+ma from the room with multiplier m, with arithmetic coordinate by coordinate. A pair from different rooms determines a unique a and b because the difference of two multipliers is invertible in both fields.

Run the same 28 rounds on all lines of that outer parallel class. Every cross-room pair meets exactly once. Each unused position removes one person from a different four-room table, leaving three triples per round. This adds 28(u−1)/3 rounds to the initial nine. Only three pairs remain, too few to fund one more round. Both the 109-person and 445-person instances were expanded and checked pair by pair.

The same construction accepts any nine-round, seven-table seed on 28−s people with 0 ≤ s ≤ 7. Its larger instances have exactly s(s−1)/2 absent pairs, all inherited from the seed. This includes the previously constructed 22- and 23-person schedules. The use of transversal designs to combine group-divisible designs is standard. [Miller, Valkov and Abel on resolvable design constructions](https://doi.org/10.3390/sym18020269)
