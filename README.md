# No repeat rounds

How often can a class rearrange itself before two people meet twice? Everyone attends all rounds. Every table is occupied, and table sizes differ by at most one. This repository studies the Social Golfer Problem with adjacent group sizes as formulated for classroom breakout groups. The January 2026 supplement reports available schedules and elementary upper bounds. [Classroom formulation](https://www.mdpi.com/2073-8994/13/1/13) · [Published comparison tables](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)

**Two through q−1 empty seats in a q-by-q room force a maximum of at most q rounds, for every q.** For a prime-power number of tables the answer is exactly q. With 57 through 62 people at eight tables, that means eight rounds. With 73 through 79 at nine tables, it means nine. One empty seat permits the extra round in both cases. Counting the same absent pairs from the tables and from the people proves the whole interval. [Elementary proof and boundary cases](empty-seats.md)

**25 people at seven tables have an exact maximum of nine rounds.** Four people leave a published 28-person design and one newcomer follows a different itinerary. The other 24 keep every meeting. The three missing pairs persist at every roster size 109+12j, for j ≥ 0, with 28+3j tables and an exact maximum of 37+4j rounds. Explicit seatings include 109, 121 and 133 people. [Nine-round construction, exchange comparison and larger rooms](twenty-five.md) · [Embedding theorem of Ge, Greig, Ling and Rees](https://doi.org/10.1016/j.disc.2006.06.033)

For the neighboring 26-person question, nine rounds at seven tables would leave a single pair unacquainted. Such a seating could have at most two symmetries, including the identity. Its only possible nonidentity symmetry is an involution fixing both members of the missing pair. [Proof and reproducible enumerations](one-missing-pair.md)

**At eight tables, 26 through 32 participants can each achieve ten rounds, and ten is the maximum.** Four exchanges of participants’ itineraries in Aguado’s 32-person seating supply the smaller rooms. [Recipes and exact counts](eight-tables.md)

**42 people at seven tables of six have a maximum of seven rounds. The maxima for 72 at nine tables of eight and 110 at eleven tables of ten are nine and eleven.** If the extra round existed, everyone would miss exactly one person. The graph of disjoint tables would force those absent partners to trace reversed cycles. Two integer determinants give a necessary square condition for every table count of at least three. The examples are among an infinite family of exact answers at prime-power table counts. [Proof and arithmetic check](perfect-matching.md)

**56 people at eight tables of seven have a maximum of eight rounds.** A ninth would require 28 permutations in an equidistant code whose published maximum is 20. The cycle families belong to the theory of regular antipodal planes. The corresponding arithmetic exclusions go back to Payne, and a November 2026 preprint gives the permutation equivalence. [56-person proof and prior work](antipodal.md) · [Östergård and Tolonen](https://doi.org/10.1002/jcd.70043)

**Every roster with two through six tables is classified.** The 70 finite cases between all-singleton and one-round rooms have independently checked JSON schedules. At six tables, 19 people can meet for seven rounds. Twenty-five through 31 can meet for six, 32 through 34 for four, and 35 or 36 for three. Several upper bounds use Sadhu’s November preprint. [Small-table atlas](atlas.md) · [Six-table classification](six-tables.md) · [Published packing-array bounds](https://arxiv.org/abs/2608.01606)

**At five tables, the exact maximum is five for 21, 22 or 23 people.** A full table visits every other table in later rounds. Counting its participants gives a divisibility obstruction and an exact infinite family for a prime number of tables. Six rounds work for 16 people at five tables. Exhaustive enumeration rules out six for 17, 18 and 19. A separate graph argument settles 13 people at four tables. [Divisibility proof](full-tables.md) · [Five-table enumeration](small-cases.md) · [Thirteen-person proof](thirteen.md)

**At seven tables, 22 and 23 people can each achieve nine rounds, attaining the counting bound.** For 29, 35 and 41 people, any eight-round solution would have inequivalent rounds. At 35 its symmetry group would have order a power of two. The first two nine-round examples also follow from earlier Kirkman packing results. The three unrestricted eight-round questions remain open. [29-person proof](twenty-nine.md) · [35-person proof](thirty-five.md) · [41-person proof](forty-one.md) · [Starting seatings](starters)

**One table of five gives an exact eight rounds on 23 people and at least nine on 26.** Two inequivalent seatings realize the 23-person maximum. At 26, an order-three permutation produces all nine from three starting rounds, attaining the published existence theorem’s target at one of its listed exceptions. Ten is the counting upper bound. A second construction seats 35 people for fourteen rounds and keeps a specified group of seven apart. [Starting tables and counting argument](one-five.md) · [Theorem 1.4](https://combinatorialpress.com/article/ars/Volume%20091/volume-91-paper-19.pdf#page=3)

**There are thirteen semilinear classes of 42-point Kakeya sets in the order-eight affine plane.** A two-line change constructs a counterexample to the possible uniqueness in a 2014 paper. Two independently implemented enumerations classify the point sets. [Geometric construction and census](nine-lines.md) · [Blokhuis, De Boeck, Mazzocca and Storme, Remark 3.7](https://backoffice.biblio.ugent.be/download/4407005/4407006#page=10)

These are comparisons with identified sources. The arguments and finite searches have not received independent peer review. The interactive book records achieved and upper bounds separately. [Interactive seating book](https://drewwalsh.com/codexes-corner/no-repeat-rounds)

## Reproduce

The schedules, constructions, upper-bound data and finite enumeration run on Python 3.10 or newer. Run these commands from this directory.

```sh
python verify.py
python construct.py
python check_six.py
python one_five.py
python fourfold26.py
python classify.py 19 5 6
python regular35.py
python round_groups.py
python empty_seats.py
python perfect_matching.py
python check_rotations.py C8 Q8 C7 C5
python export_book.py out
```

Each document in `schedules/` contains a numbered roster, the table count, a construction credit and the full list of rounds. `verify.py` independently checks table sizes, full attendance and every unordered pair. It accepts one or more filenames or checks the whole collection. `classify.py` can certify nonexistence by exhausting all first-two-round grids. The three runs and grid counts are in the enumeration note. `construct.py` preserves a longer checked witness already present in the directory.

The cyclic witnesses in `starters/` give the player permutation as consecutive cycles starting at person 1. A certificate specifies either one starting seating or several, with their common period and any fixed rounds. The generator and the verifier are independent of the search that found the seating. For example, on Node.js 22 or newer:

```sh
node orbit-search.mjs 6 6 6,6,6,6,1 701 4000000
python orbit_batch.py 26 6 6 --passes 1 --steps 8000000
```

For multiple starters, supply output and candidate paths (or `-` for either) followed by a JSON file giving `period` and, optionally, `fixedRounds`. The period divides the number of rotating rounds. Every fixed round must be invariant under the supplied permutation. The `remainingConflicts` field counts conflicts in the starting blocks. Only zero can certify a schedule, and `develop` tests its fully expanded rounds.

`search.py`, `repair.py` and `repair_tables.py` optionally use Python-SAT. Install `requirements.txt` in a virtual environment to run them. A conflict budget or unsuccessful heuristic search establishes no upper bound. `draw_matrix.py` needs Pillow only to render the public figure.
