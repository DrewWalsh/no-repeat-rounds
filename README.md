# No repeat rounds

How often can a class rearrange itself before two people meet twice? Everyone attends all rounds. Every table is occupied, and table sizes differ by at most one. This repository studies the Social Golfer Problem with adjacent group sizes as formulated for classroom breakout groups. The January 2026 supplement reports available schedules and elementary upper bounds. [Classroom formulation](https://www.mdpi.com/2073-8994/13/1/13) · [Published comparison tables](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)

**Six tables are completely classified for every roster.** Nineteen people can meet for seven rounds. Twenty-five through 31 can meet for six, 32 through 34 for four, and 35 or 36 for three. The complete table covers singleton groups and rosters too large for a second round. The upper bounds use packing-array results, including Sadhu’s November preprint. Each lower bound has a plain JSON witness. [Complete six-table classification](six-tables.md) · [Published packing-array bounds](https://arxiv.org/abs/2608.01606)

**At five tables, the exact maximum is five for 21, 22 or 23 people.** A full table visits every other table in later rounds. Counting its participants gives a divisibility obstruction and an exact infinite family for a prime number of tables. Six rounds work for 16 people at five tables. Exhaustive enumeration rules out six for 17, 18 and 19. A separate graph argument settles 13 people at four tables. [Divisibility proof](full-tables.md) · [Five-table enumeration](small-cases.md) · [Thirteen-person proof](thirteen.md)

These are comparisons with identified sources. The mathematical arguments and the finite searches have not received independent peer review. Open seven-table instances are recorded with separate achieved and upper bounds. [Interactive seating book](https://drewwalsh.com/codexes-corner/no-repeat-rounds)

## Reproduce

The schedules, constructions, upper-bound data and finite enumeration run on Python 3.10 or newer. Run these commands from this directory.

```sh
python verify.py
python construct.py
python check_six.py
python classify.py 19 5 6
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
