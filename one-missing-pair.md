# The ninth round for 26

At seven tables, 26 people form five groups of four and two groups of three. Nine rounds would use 324 of the 325 possible pairs. The problem is to realize that single missing pair while balancing all nine rounds. Eight rounds are available. [Eight-round seating](schedules/26-7.json)

Call the two absent partners P and Q. A participant who visits a three-person table s times meets 27−s others. P and Q must therefore each visit three small tables. Each of the other 24 people visits exactly two. This has two consequences for the search.

- Every symmetry preserves the pair {P,Q}. A Sylow 3-subgroup of a group transitive on nine rounds would itself be transitive and would fix both P and Q. Their table sizes vary, so nine equivalent rounds are impossible.
- Under an order-three symmetry cycling the rounds in three triples, every fixed person visits a multiple of three small tables. Only P and Q can be fixed, and both are fixed. Thus the other 24 people form eight triples. A search of this symmetry type can use three starting seatings. [Pair-orbit search](nine_at_26.py)

There is also a symmetry-free representation. Record each of the other people by the ordered pair (i,j) of rounds in which they meet P and Q. Here i and j are different. No two people have the same ordered pair because they would meet twice. This gives a simple directed graph on nine round labels. The outgoing and incoming degrees are three at six labels and two at the other three, with a separate choice of the three labels for each direction. After placing the two distinguished tables in a round, the remaining five tables must group the other directed edges without repeating a tail or a head. Edges with distinct tails and distinct heads must meet exactly once overall.

For a search starting near a solution, take a resolvable 28-person design and remove two people. Make the one damaged round balanced by changing one seat. This produces a nine-round candidate with just two repeated pairs. One repair keeps some whole tables. A second repair freezes specific people through all nine rounds and enumerates entire itineraries for the others. An itinerary may meet each fixed person at most once. If s people are mobile and a fixed person has s vacant seats across their tables, every candidate itinerary must meet them. The final search chooses itineraries that fill every vacancy and agree pairwise at most once. A successful seating is checked directly. An unsuccessful sampled repair leaves the unrestricted question open. [Starting design](maximal_arc.py) · [Table repair](leave_repair.py) · [Itinerary repair](mobile_tracks.py)

## A common core with 28 people

Kaski and Östergård classified all seven resolutions on 28 people. A four-for-one exchange in their third resolution solves the 25-person case. A four-for-two exchange would give 26 people while leaving the other 24 people’s table choices intact. I tested **all 143,325 choices** of a resolution and four departing people. None allows two replacement itineraries, whether or not the two newcomers meet one another. Thus any nine-round 26-person solution would share at most 23 unchanged participant itineraries with a complete 28-person resolution, even allowing arbitrary consistent relabeling. [25-person construction](twenty-five.md) · [Published classification](https://doi.org/10.2478/s12175-009-0113-8)

The same test for 24 people deletes six and seats two newcomers. All **2,637,180 choices** of six and a resolution were exhausted. No two itineraries fill the vacancies. The 24-person question remains open. Another search allows the occupants of the remaining tables to change in the damaged rounds, trying every way to balance each round with the minimum number of moves. It also found no 24-person schedule from the seven starting resolutions. [Two-person search](two_new_people.mjs) · [Rebalancing damaged rounds](rebalance_unital.mjs)

The two-person program enumerates the pair of tables for the two newcomers in each round, including a shared table when the final sizes permit it. A partial assignment is rejected as soon as either person repeats a fixed partner or the two newcomers meet twice. Interchanging their names in the very first round where they separate gives the same seating, so one of those two labelings suffices. An independent general exchange program permits any number of newcomers and checks their itineraries by exact cover. On the successful 25-person example it recovers the four exchanged rows from the published data. [General search](exchange_people.py)

## A round that every symmetry would preserve

**In any nine-round schedule on 26 people, the order of the symmetry group would be a power of two.** In particular, some round would be preserved by the entire group. Within that round at least one of its five four-person tables would also be preserved. In each case the group acts on a set of odd size, and orbits larger than one have even size.

Any symmetry of odd prime order fixes P and Q individually because their absent pair is unique. An element of order seven fixes at least two of the nine rounds. In a fixed round the two small tables and the five large tables, and then all their occupants, must be fixed. The same argument excludes primes greater than seven.

An element of order five fixes the two small tables pointwise in any fixed round. If all rounds are fixed, all small-table visitors are fixed, and everyone visits a small table. Otherwise it fixes four rounds and at most seven people, since two fixed people seated together in a moving round would meet again. The number of fixed people is one modulo five and includes P and Q, so it is six. The two small tables in each fixed round would use all six people. In four such rounds that gives 24 meetings among only fifteen possible pairs.

## Exhausting order three

If an element of order three fixes every round, a moved person can meet a fixed person only at a table that contains their entire orbit of three. This happens at most once and leaves room for at most one fixed person. The moved person must meet both P and Q.

If both moving and fixed rounds occur, the number of fixed people is at most seven, is two modulo three, and includes P and Q. Thus it is two or five. There are at least three fixed rounds. In each, both small tables and at least two large tables are invariant. At most one of these tables can be filled entirely by fixed people. Every other invariant table contains a whole orbit of three. This needs at least nine different three-person orbits across the fixed rounds. At most eight exist.

This leaves three cycles of rounds, with no fixed round. Everyone fixed visits a multiple of three small tables. Only P and Q qualify. The other 24 people form eight orbits of three. In each of three starting rounds write down how many people from each orbit occupy each table. The other two rounds in that cycle follow by adding one or two to the labels within every orbit.

- Each orbit occupies exactly one seat with P and one with Q across the three starters. Its three internal pairs meet once each, so it has exactly one double seat in some ordinary table. Its other seven seats are single. Across the starters two seats from the orbit must be at small tables.
- Two different orbits have nine pairs to cover. A cross meeting in a starter accounts for three of them. Their occupancy rows therefore have dot product three, counting the seats at P's and Q's tables as well.
- P's starter table has two ordinary partners once and three partners twice. Label the ordinary orbits in those groups of two, three and three. Q has the same group sizes, with their small starter either coinciding with P's or following it. Sorting names within each of P's three groups gives 70 possible assignments for Q.

The remaining five table columns per starter have known capacities. Place one orbit at a time, retaining every row with the required internal pair, small-table count, cross products and remaining capacities. Columns of equal size with identical entries so far can be ordered by their next entry. At a completed occupancy, assign the labels 0, 1 and 2 to each orbit's seats in each starter. A translation permits label zero to be the member first seated with P. The two people fixed throughout already meet everyone they should.

Two implementations exhaust all 70 anchor assignments. The Python version expands every member's actual table in all nine rounds. It finds 1,422 completed occupancies before checking labels. The JavaScript version also orders interchangeable orbits and tests the three relative differences directly. It examines 587 completed occupancies. Neither yields a schedule. These are search counts under the stated orderings. Cauchy's theorem now excludes every odd prime divisor of the group order. The unrestricted existence question still has bounds eight and nine. [Direct table check](threefold26.py) · [Relative difference check](threefold26.mjs)

```sh
python threefold26.py
node threefold26.mjs
```

## At most four symmetries

**The whole group has order at most four, counting the identity.** Every involution fixes P and Q separately. It preserves either one round or three and fixes at most four people. Here an involution means a nonidentity permutation whose square is the identity.

First suppose an involution fixes every round. Two people exchanged by it form a pair of twins. If P and Q are fixed, a twin can meet either of them only at an invariant table containing both twins. The twins can meet each other only once, and P and Q cannot share that table. If P and Q are exchanged, P cannot sit at an invariant table, so cannot meet any fixed person. Hence nobody is fixed. The twelve ordinary pairs of twins must each meet once. Each invariant table must seat exactly two twin pairs and must be a quadruple. There are only six such tables in total, but each of nine rounds has an odd number of quadruples and needs at least one invariant quadruple. Both possibilities are impossible.

Now suppose some rounds move. The number of fixed rounds is s = 1, 3, 5 or 7. Fixed people must have different tables in a moving round. Their number f is even and at most six. The following small enumeration retains the identities of all f fixed people.

1. In a fixed round the number of invariant triples is 0 or 2 and the number of invariant quadruples is 1, 3 or 5. An invariant triple seats one or three fixed people. An invariant quadruple seats zero, two or four. All remaining seats at invariant tables come in whole twin pairs.
2. Every ordinary twin pair must meet in a fixed round. Count (26−f)/2 such meetings, subtracting one if P and Q are exchanged. Each pair of fixed people must meet in a fixed round except for {P,Q} if both are fixed.
3. Assign the named fixed people to the indicated seats in each fixed round. Reject repeated pairs and require all their prescribed meetings. For each person, subtract the small-table visits used from the two or three they are owed. The remaining visits must occur in pairs of moving rounds, so their number must be even and at most 9−s.

Exactly three inventories pass. Each entry describes the numbers of fixed people at the invariant tables of one round. Parentheses give the triples first, then the quadruples. [Complete enumeration with fixed names](involutions26.py)

| Fixed rounds | Fixed people | Invariant tables |
| ---: | ---: | --- |
| 1 | P, Q | Once: (1,1) and (0,0,0,0,0) |
| 3 | P, Q | Three times: (1,1) and (0) |
| 3 | P, Q, A, B | Once: (1,1) and (2). Twice: no triples and (0,2,2) |

In particular every involution preserves P and Q individually. The whole group acts faithfully on rounds since a nontrivial kernel, being a 2-group, would contain an involution fixing every round. An element of order four must cycle the rounds in two fours and one singleton. With just one cycle of four its square would fix five rounds. Such an element must exchange P and Q, since it cannot preserve the three small-table rounds of P. This also excludes order eight, whose square would have order four and fix P and Q separately.

Let K be the subgroup fixing P and Q separately. Every nonidentity member is an involution, so K is an elementary abelian 2-group. Its permutation action on P’s three small-table rounds has order at most two. The kernel of this action fixes those three rounds, and every nonidentity kernel element moves each of the other six. A group acting freely on six objects has order dividing six. The kernel therefore has order at most two, giving |K| ≤ 4 and at most eight elements overall.

If there were eight, choose g outside K, necessarily of order four, and an involution h in K outside the subgroup generated by g. That cyclic subgroup has index two. Conjugation by h either inverts g or fixes it. In the former case gh is an involution interchanging P and Q, already excluded. In the latter case h commutes with g. In the unique round fixed by g², both P and Q sit at triples, by the first inventory. The other two small-table rounds of P are opposite positions in one four-cycle of g. Hence h preserves both four-cycles individually. On each it acts as either the identity or the half-turn. Different choices on the two cycles would fix five rounds. Identical choices give the identity or g². Both contradict the choice of h. This proves the bound.

## Only one possible involution

The two groups of order four can also be excluded. **A nine-round seating would have at most one nonidentity symmetry.** That symmetry would be an involution fixing P and Q individually.

First consider the group with three involutions, the Klein four-group. Its round orbits have sizes one, two or four. The number of globally fixed rounds is odd and at most three. Three would leave six other rounds, and any orbit of size two would give some involution five fixed rounds. Six cannot be divided into fours. Thus there is one globally fixed round. P’s three small-table rounds form an invariant set, so there is an orbit of size two. Every involution can stabilize at most one such orbit pointwise. Counting to nine now gives orbit sizes 1, 2, 2 and 4. Each size-two orbit has a different involution as its stabilizer.

The remaining involution fixes only the global round. Its inventory puts P and Q in triples there and fixes just those two people. P’s other two small-table rounds are exactly one of the size-two orbits. Its stabilizer fixes three rounds and has P at a triple in all three, so its inventory fixes just P and Q. The stabilizer of the other size-two orbit also fixes three rounds, but P sits at a quadruple in two of them. The last inventory shows it would fix four people. The number of orbits on the roster would now be (26+2+2+4)/4, by averaging the fixed-point counts. This is not an integer.

For the cyclic group of order four, label its generator g. Its fixed round contains two triples interchanged by g. Their four ordinary occupants form one orbit A, with its even labels in P’s triple and its odd labels in Q’s. All other ordinary participants form five more orbits of size four. Within the fixed round, an odd number j of the five quadruples contain an entire orbit. The others come in exchanged pairs. Each exchanged pair holds two orbits whose even members share one table and whose odd members share the other. Label origins within an orbit can be chosen to give these parities.

There are two starting rounds besides the fixed round. Each generates four rounds by adding one to the labels in every orbit and exchanging P and Q. In the first starter P sits at one triple and Q at a quadruple. In the second both sit at quadruples. These choices cover every case because P’s two small-table rounds besides the fixed round form a single orbit of g². Q’s are their images under g.

- Each ordinary orbit has four seats in each starter. Across the two starters, A must have one seat at a distinguished person’s table and one at a triple. Every other orbit must have two of each. Each starter seat produces four visits in the full seating.
- Every pair of opposite labels already meets in the fixed round. An orbit occupying a whole quadruple there has all eight starter seats in distinct table positions. Each other orbit must place exactly one adjacent pair together in a starter, covering its four remaining internal pairs.
- Two ordinary orbits have sixteen pairs to cover. Their two occupancy rows have dot product four, or two if the orbits share exchanged quadruples in the fixed round.

Enumerate integer rows satisfying these counts and the fourteen table capacities. Equal columns may be arranged in decreasing lexicographic order. Interchangeable participant orbits may also be arranged in decreasing order, as witnessed by the lexicographically greatest entire matrix under those relabelings. For j equal to 1, 3 and 5, respectively, the enumerator reaches 4,404, 828 and 358 completed occupancy matrices under its ordering rules. Within each matrix, assign the four actual labels to each orbit’s seats. One check expands every label through all nine rounds and compares actual tables. A second check counts the meetings of label zero with each relative label directly. Neither finds a compatible seating. [Occupancy search and both checks](fourfold26.py)

```sh
python involutions26.py
python fourfold26.py
python fourfold26.py --method differences
```
