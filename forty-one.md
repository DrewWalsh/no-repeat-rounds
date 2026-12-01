# One person below the absent-partner case

**If 41 people at seven tables can have eight rounds, no involution can interchange the rounds in four pairs. The rounds also cannot all be equivalent under the symmetries of the seating.** Seven rounds are available. The unrestricted eighth round remains open. [Seven-round seating](schedules/41-7.json) · [The obstruction at 42 people](perfect-matching.md)

Each round has six tables of six and one table of five. Someone who attends the small table d times meets exactly 40−d people and has d absent partners. Summing the small-table visits gives 40, so there are twenty absent pairs. If every person attends the small table at most once, an extra person can occupy it in every round. The eight small tables would give this newcomer forty different partners. That would create eight rounds at 42, already ruled out. It follows that at least two people meet everybody and at least one person visits the small table twice.

## An involution would force a matching

Suppose a symmetry of order two fixes no round. Every person interchanged with another must miss their partner. Every two fixed people must also miss each other. In either case, their unique meeting would have to occur in a fixed round. If the involution fixes f people, this accounts for at least

```text
(41−f)/2 + f(f−1)/2 = 20 + (f−1)²/2
```

absent pairs. There are only twenty. Thus exactly one person is fixed and every absent pair consists of two people interchanged by the involution. No one misses two partners. The extra-person argument gives the contradiction.

## Why transitivity would supply such an involution

If all eight rounds were equivalent, a Sylow 2-subgroup of the symmetries would act transitively on them. This follows by extending a Sylow 2-subgroup of a round stabilizer. The group fixes a person P because 41 is odd. P’s table size must be constant. If P occupied the small table in every round, anyone who missed P would never attend a small table and would therefore meet everyone, including P. Yet eight visits to the small table give P eight absent partners. P must instead occupy a large table every round and meet everyone.

Separate the other forty people by the round in which they meet P, into eight sets of five. A group element fixing every round preserves each set. In round r, the seven sets other than set r each occupy five of the six tables away from P, missing one table. A large table away from P contains one from each of six sets and misses just one. The small table misses two sets. Thus the six tables have six distinct sets of missing labels and are each preserved individually. A person outside P is now fixed by intersecting two of their tables in different rounds. The group acts faithfully on the eight rounds.

A nontrivial finite 2-group has a central involution. In a faithful transitive action, a central permutation fixing one round fixes them all and is the identity. The central involution therefore fixes no round, the possibility just excluded.

The same argument applies when there are q tables, q+1 is a power of two, and q(q−1) people have already been proved unable to achieve q+1 rounds. One fewer person would have an odd roster and exactly one small-table visit per absent partner. The involution count and the identification of tables by their missing sets carry over word for word.
