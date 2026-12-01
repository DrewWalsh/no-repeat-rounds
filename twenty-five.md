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

## Every twelfth chair

**For every integer j ≥ 0, exactly 37+4j rounds are possible for 109+12j people at 28+3j tables.** Three tables have three people in each round and all other tables have four. The only pairs that never meet are the original newcomer's three absent partnerships. Thus 121 people have an exact maximum of 41 rounds, 133 people have 45, and 145 have 49.

Ge, Greig, Ling and Rees prove the embedding needed here. For every v ≥ 112 with v ≡ 4 modulo 12, there is a resolvable four-person design on v points with a resolvable 28-point subdesign. Each internal parallel class sits within a single parallel class of the complete design. In their Theorem 56 take a = 9 and b = (v−1)/3, with b ≡ 1 modulo 4. The potentially excluded set S₉ is empty in Theorem 53. This is an existence theorem for the outside of the room. The 25-person schedule supplies the inside. [Ge, Greig, Ling and Rees, Theorems 53 and 56](https://doi.org/10.1016/j.disc.2006.06.033)

Remove the 28-point subdesign's blocks from its nine internal rounds. The remaining blocks in those rounds cover exactly the v−28 outsiders. Pair those blocks with any nine-round, seven-table seed on 28−s people. Assign its people distinct names from the 28 original slots. In every other round the 28 slots lie at distinct tables, since every pair of slots already met inside. Leave the s unassigned slots empty in those rounds. Each round now has s triples, with all remaining tables full.

Every outsider still meets every other outsider. Each retained person inside meets every outsider once, because their assigned slot had precisely those meetings in the complete design. Only the seed determines the missing pairs. There are s(s−1)/2, obtained by subtracting the seed's nine rounds of pair meetings from all pairs in the seed. The larger seating has (v−1)/3 rounds. For v ≥ 112 and s ≤ 7, one more round would use 3v/2−3s pairs, more than the s(s−1)/2 left. This proves optimality.

Besides s = 3, the notebook has nine-round seeds for **s = 0, 1, 5, 6 and 7**. For s = 7 use nine of the ten rounds of the 21-person Kirkman system. The same argument gives an exact maximum of 37+4j rounds for all six roster sizes v−s at v/4 tables. A nine-round seed at 26 or 24 would settle the two remaining values s = 2 and s = 4 throughout this progression.

## Building the 121- and 133-person examples directly

The program constructs both sizes using five groups. Start in the sixteen-point affine plane over the four-element field. Keep one distinguished point aside. The five lines through it divide the other fifteen points into five groups of three. In each direction, discard the line through the distinguished point. The three remaining lines cover every point outside the group they miss. Every pair in different groups still meets exactly once.

Replace each of the fifteen points by h positions, where h is 8 or 9. Each retained line has four original points. Use the h-element field to meet all pairs between their four sets of positions in h rounds. For slope a and table b, take position b−ja in set j, using four distinct field elements j. The result has five groups of 3h positions. Each group is omitted by h partial rounds, and all cross-group pairs meet once.

At h = 8 add four shared positions to the 24 positions in each group. In a full 28-person design let those four shared positions form a table in one round. The other eight local rounds fill the eight partial rounds that miss this group. The remaining six tables on its 24 positions join the corresponding tables for the other four groups in a final round, with one copy of the four shared positions' table. This gives 124 positions and a 28-position room whose nine rounds can be replaced. At h = 9 add just one shared position to each group of 27. All nine local rounds fill partial rounds. This gives 136 positions and the same kind of room.

Filling these two rooms with the 25-person seed gives 7,257 distinct meetings for 121 people and 8,775 for 133. These are explicit schedules. The general existence theorem also applies at sizes for which the notebook has no exported seating. [Frame construction](frame_lift.py) · [121-person schedule](schedules/121-31.json) · [133-person schedule](schedules/133-34.json)

```sh
python frame_lift.py schedules/25-7.json 8
python frame_lift.py schedules/25-7.json 9
```
