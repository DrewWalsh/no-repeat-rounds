# Eight rounds for 35 people would have to differ from one another

Seat 35 people at seven tables of five. Seven rounds can be constructed over the field of seven elements. Eight is the counting limit, and the published comparison lists seven. We obtain two restrictions on any eight-round solution. **Its symmetries cannot carry every round to every other round, and it cannot have a symmetry of order seven.** An eight-round solution with fewer symmetries remains open. [Miller, Valkov and Abel, Table 4](https://eprints.gla.ac.uk/377866/5/377866.pdf#page=25)

A symmetry means a permutation of the people that carries whole rounds to rounds. Table names and the order of seats have no significance. In eight rounds every person meets 32 of the other 34 people. Call the two they miss their absent partners. Any two people who meet determine a unique round.

## An involution that fixes the rounds

Suppose a nonidentity symmetry of order two fixes every round. It has an odd number `f` of fixed people. A fixed person always sits at an invariant table. Whenever a moved person sits at such a table, their exchanged partner has to sit there too. This can happen only once. Consequently the moved person can meet at most three fixed people, all on that one occasion. They can miss only two people, so `f ≤ 5`.

If `f = 5`, each of 30 moved people misses at least two fixed people. The five fixed people have room for only ten absences between them. If `f = 3`, a moved pair can meet all three fixed people only by sitting with all three together. This can happen for at most one moved pair, because the fixed people cannot meet twice. Each of the other 15 moved pairs must meet a fixed person and can meet only one. An invariant table contains an odd number of fixed people. This gives at least 60 absences incident to the three fixed people, who can have at most six. Thus **the involution fixes exactly one person**.

## Passing from arbitrary symmetries to eight round labels

Suppose the symmetry group is transitive on the eight rounds. Choose a Sylow 2-subgroup of a round stabilizer and extend it to a Sylow 2-subgroup `P` of the whole group. The index of the two subgroups is eight by orbit–stabilizer, so `P` still acts transitively. A group of order a power of two acting on 35 people fixes someone, since every orbit of size greater than one has even size. Call a fixed person Pat.

The two absent partners of Pat form an invariant pair. Let `K` be the subgroup of `P` fixing all rounds. Any nontrivial subgroup of `K` contains an involution. No involution in `K` can fix Pat and both absent partners, by the preceding count. The action of `K` on this pair is therefore faithful, and `K` has order one or two. If it has order two, its nonidentity element exchanges the pair. The subgroup of `P` fixing both partners individually then has index two, intersects `K` trivially, and induces the entire original action on rounds. In both cases we have a transitive group of player permutations acting faithfully on the eight rounds and fixing Pat.

## Ruling out an eight-element group acting regularly

First suppose the faithful group contains a subgroup `R` of order eight transitive on the rounds. Only the identity in `R` fixes a round. The 32 people who meet Pat belong to four eight-person orbits, since fixing one of them also fixes the round of their meeting. Pat's two absent partners cannot meet one another either. Their unordered pair is invariant and its meeting would give an invariant round. These three people each meet everyone in the four large orbits.

In each large orbit an involution sends a person to an absent partner. Otherwise it would exchange the two people at their unique meeting and fix that round. Different involutions give different partners on a regular orbit. There can be at most two involutions. A group of even order has an odd number of involutions, by pairing the other nonidentity elements with their inverses. Thus there is precisely one.

The other absent partner of each person in a large orbit must come from another large orbit. Indeed, within a regular orbit the missing pairs already supplied by the unique involution form a perfect matching. Another invariant matching there would correspond to another involution, by taking the image of the identity under its partner map and using equivariance. Thus the four large orbits form two matched pairs of orbits. Across a matched pair eight meetings are absent. Across any other pair of orbits everyone meets everyone.

Write down the seven occupancies of one large orbit in a starting round as a vector `a`. The first three tables hold Pat and the two absent partners, separately. In Pat's table there is one member of each large orbit. Across the next two tables combined there are two members of each large orbit. This follows by counting the 16 meetings of that orbit with the two partners over eight equivalent rounds. The remaining four tables each hold five people.

There are 28 pairs within a large orbit. Four are absent, so 24 meet, exactly three per round. Consequently `sum(a) = 8` and `a·a = 8 + 2×3 = 14`. The first three entries are `(1,b,2−b)`. With these conditions there are only 36 possible vectors. Two matched orbits have dot product `(64−8)/8 = 7`. Two orbits from different pairs must have dot product eight. Of the 192 ordered vector pairs with dot product seven, **none admits a third vector with dot product eight against both**. This last enumeration needs just three loops. [36-row calculation](regular35.py)

## The transitive groups without a regular subgroup

Every 2-subgroup of the permutations of eight rounds lies in a conjugate of the group of swaps of the branches of a complete binary tree with eight leaves. That group has order 128, the largest power of two dividing `8!`. Enumerating its subgroups gives 576 in total, of which 85 are transitive and 32 are regular. Only three transitive subgroups contain no regular subgroup. They each have order 32.

Take anyone who meets Pat in round one. For an involution that fixes no round, the image of this person is an absent partner. Distinct images of round one give distinct images of the person, since each meets Pat just once. In each of the three exceptional groups, involutions fixing no round send round one to **three distinct rounds**. This would require three absent partners. It completes the exclusion of every transitive group. The subgroup calculation starts with the identity and builds every index-two extension. Every finite nontrivial 2-group has a normal subgroup of index two, so this reaches the entire list. [Subgroup enumeration](round_groups.py)

## An order-seven symmetry is also impossible

An order-seven symmetry has at least one fixed round among eight. In a fixed round it must cycle the seven tables. Fixing them all would fix every person, since a table has only five seats. Thus the 35 people form five orbits of seven. Each table in a fixed round holds one member of each orbit. If all eight rounds were fixed, a person would miss the other six people in their orbit. Hence there is one fixed round and one cycle of seven rounds.

Label the people in each orbit modulo seven so that equal labels meet in the fixed round. In a starting round of the seven-cycle, every orbit has seven seats. A person can miss only two partners. Of the three possible within-orbit differences up to sign, at least two and at most three must occur. The only possible sorted occupancies are `(2,2,1,1,1,0,0)`, `(2,2,2,1,0,0,0)` and `(3,1,1,1,1,0,0)`. Two orbits have at most six cross differences left after the fixed round, and must use at least four. An orbit using just two within-orbit differences must use all six cross differences against each other orbit.

These restrictions and five seats in every column leave eleven occupancy profiles up to relabeling. For each we checked every placement of the seven labels in each orbit. There is no completion. A second implementation expands the actual round and table of every person and checks pair meetings directly for all eleven profiles. By Cauchy's theorem, seven cannot divide the order of the symmetry group of an eight-round solution. [Occupancy and difference calculation](thirty_five.py) · [Direct meeting check](check_rotations.py)

```sh
python regular35.py
python round_groups.py
python thirty_five.py
python check_rotations.py C7
```
