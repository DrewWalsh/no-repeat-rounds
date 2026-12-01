# Why one rotating seating fails at 29 people

Seven tables seat six groups of four and one of five. Seven rounds are known, and the unrestricted upper bound is eight. We investigated a natural way to try for eight. Start with one seating and apply every element of a group of eight player permutations. This technique gave the six-table schedules for 25 and 26 people with a group of order six. **No group of order eight can generate an eight-round schedule for this 29-person roster from one starting seating.** Whether eight unrestricted rounds exist remains a separate question. [Published 29-person comparison, Table 4](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)

## Counting the allowed partners

In an eight-round schedule every person meets at least 24 distinct people. Each appearance at the five-person table adds one more. A pair seated together in the initial round must have eight distinct images as an unordered pair, or it would meet twice.

A nonidentity permutation can fix at most five people. If it fixed six, one of them could never meet any of the other five and could meet only 23 people. More generally, anyone fixed by an element with five fixed points already has four forbidden partners and must always sit at a four-person table.

There must be an orbit of eight people. Otherwise every orbit has size at most four and the 29 people occupy at least eight orbits. The orbit-counting lemma gives eight times the number of orbits as the sum of the numbers of fixed people over all group elements. This sum is at most `29 + 7 × 5 = 64`. Equality is forced. Every nonidentity element then fixes five people and every person is fixed by one of them. Nobody could sit at the five-person table.

The five groups of order eight can now be considered explicitly.

- **Dihedral group and elementary abelian group.** They have five and seven involutions respectively. A person in an eight-point orbit cannot sit with their image under any involution, since the involution would swap the two people. These are at least five distinct forbidden partners, exceeding the four available.
- **The product of cyclic groups of orders four and two.** All members of a short orbit share a nontrivial stabilizer, since the group is abelian. In an orbit of size `m = 1, 2, 4`, each person can meet at most `29−m` people. A single member of that orbit in the initial five-person table would make each of them attend the large table at least `8/m` times. In each of the three cases `24+8/m > 29−m`. Short orbits cannot supply a large-table participant. A person in a full orbit has three forbidden involution partners and can meet at most 25 people, so can attend the large table at most once. Each full orbit can contribute at most one of its members to the initial large table. There are at most three full orbits for five available seats.
- **The cyclic and quaternion groups.** Each has a unique involution, central in the group and contained in every nontrivial subgroup. All people in short orbits are fixed by it and cannot meet one another. There is at least one such person since 29 is not divisible by eight. That person needs at least 24 partners, forcing exactly three eight-person orbits and five other people. Every short-orbit person meets all 24 others and always sits at a table of four.

## The finite calculation for the last two groups

Name the three regular orbits A, B and C. Five initial tables each hold one short-orbit participant and three regular-orbit participants. Two more tables contain only regular-orbit participants, of sizes five and four. The five short-orbit participants split into orbits of sizes `4+1`, `2+2+1`, `2+1+1+1` or five singletons.

Consider one regular orbit. Five of its eight members must sit beside the short-orbit people in the starting seating. More precisely, for a short orbit of size `s`, all `8s` pairs connecting it to this regular orbit must meet once. Each initial cross pair accounts for eight of them, so precisely `s` members of the regular orbit must occupy those tables. The other three members sit at the two all-regular tables.

Within a regular orbit, label people by group elements. An unordered pair with relative difference `d` has the same images as one with difference `d⁻¹`. The involution difference is forbidden, leaving only three possible inverse pairs of differences for that orbit. Across two different regular orbits there are eight possible relative differences. Enumerating only the counts of A, B and C in each initial table, these restrictions leave respectively **9, 4, 1 and 0** occupancy profiles for the four short-orbit types. The three regular orbits can be relabeled freely.

For each profile, assign the eight group elements of A to its seats, and likewise for B and C. There is a fixed short-orbit participant. Their table must contain one member of each regular orbit. Right translations of the three regular orbits commute with the left group action, so the three occupants there can be labeled by the identity. Each remaining assignment is tested for distinct differences within its orbit and for complete coverage against each short orbit. For the quaternion group we enumerate every subgroup of each required index, including distinct choices for the two-point orbits.

Finally, assignments for two regular orbits are compatible exactly when every relative difference on a shared table is distinct. A schedule exists for a profile exactly when an A-assignment, a B-assignment and a C-assignment are pairwise compatible. There is no such triple in any of the cases. Both calculations run in seconds in the standard Python interpreter.

```sh
python eight_rounds.py --group C8
python eight_rounds.py --group Q8
python check_rotations.py C8 Q8
```

A second implementation explicitly marks the table occupied by every person in every round. It also regenerates the occupancy rows with fewer preliminary restrictions and computes the quaternion action from two permutation generators. It examines 948 cyclic and 1,770 quaternion profiles including subgroup choices. Individual assignments exist for all three large orbits in 124 and 354 of these respectively. None fit together. [Direct meeting check](check_rotations.py)

The exclusion concerns eight-element groups acting regularly on the rounds. It leaves room for less symmetric schedules, schedules with multiple starting rounds, and other actions whose induced permutation on rounds has a kernel.
