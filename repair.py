"""Keep compatible rounds of a candidate and solve exactly for their replacements."""

import argparse
import json
from itertools import combinations
from pathlib import Path

from pysat.solvers import Solver

from construct import orbit_rounds, save
from search import encode_groups
from verify import verify


def meetings(round_):
    return {tuple(sorted(pair)) for group in round_ for pair in combinations(group, 2)}


def extra_groups(n, q, used):
    neighbours = [0]*n
    for a,b in combinations(range(n),2):
        if (a+1,b+1) not in used:
            neighbours[a] |= 1 << b
    small, extra = divmod(n,q)
    def grow(roster, possible):
        if len(roster) == small:
            yield roster
            if not extra:
                return
        if len(roster) == small+1:
            yield roster
            return
        while possible:
            bit = possible & -possible
            possible ^= bit
            i = bit.bit_length()-1
            yield from grow(roster+(i,),possible & neighbours[i])
    return list(grow((),(1 << n)-1))


def repair(seed, frozen, conflicts, unique_rotations=True, target_rounds=None):
    packed = isinstance(seed['rounds'],int)
    cyclic = packed and 'starter' in seed and 'group' not in seed and not seed.get('fixedRounds')
    rounds = orbit_rounds(seed) if packed else seed['rounds']
    n,q,r = seed['players'],seed['tables'],len(rounds)
    target_rounds = r if target_rounds is None else target_rounds
    if not 1 <= frozen <= r or frozen >= target_rounds:
        raise ValueError('keep existing rounds and leave at least one target round to find')
    used_pairs = list(map(meetings, rounds))
    tested, unknown = 0,0
    for fixed in combinations(range(r),frozen):
        if cyclic and unique_rotations and fixed != min(tuple(sorted((i+j)%r for i in fixed)) for j in range(r)):
            continue
        if any(used_pairs[i] & used_pairs[j] for i,j in combinations(fixed,2)):
            continue
        used = set().union(*(used_pairs[i] for i in fixed))
        groups = extra_groups(n,q,used)
        cnf,slots = encode_groups(n,q,target_rounds-frozen,groups)
        with Solver(name='cadical195',bootstrap_with=cnf) as solver:
            if conflicts:
                solver.conf_budget(conflicts)
                sat = solver.solve_limited()
            else:
                sat = solver.solve()
            tested += 1
            if sat is None:
                unknown += 1
            if sat is not True:
                continue
            truth = {x for x in solver.get_model() if x > 0}
        added = [[[p+1 for p in group] for lit,group in zip(row,groups,strict=True) if lit in truth]
                 for row in slots]
        schedule = dict(players=n,tables=q,rounds=[rounds[i] for i in fixed]+added,
                        construction='Compatible rounds retained from a candidate and completed by exact cover.')
        verify(schedule)
        return schedule,tested,unknown
    return None,tested,unknown


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed',type=Path)
    parser.add_argument('frozen',type=int)
    parser.add_argument('--conflicts',type=int,default=20000)
    parser.add_argument('--rounds',type=int,help='target total, defaulting to the seed length')
    args = parser.parse_args()
    witness,tested,unknown = repair(json.loads(args.seed.read_text()),args.frozen,args.conflicts,
                                    target_rounds=args.rounds)
    if witness:
        save(witness)
    print(f'{tested} compatible subsets tested, {unknown} undecided, witness {witness is not None}')
