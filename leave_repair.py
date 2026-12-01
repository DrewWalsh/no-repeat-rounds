"""Repair a near-complete schedule by explicitly covering all pairs outside its leave."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
from time import monotonic

from construct import orbit_rounds,save
from repair import meetings
from repair_tables import replacement,thaw


def focused(rounds, mobile, extra, rng):
    fixed,used = [],set()
    for rd in rounds:
        eligible = [t for t in rd if mobile.isdisjoint(t)]
        rng.shuffle(eligible)
        keep = []
        for table in eligible[min(extra,len(eligible)):]:
            edges = meetings([table])
            if not (edges & used):
                keep.append(table)
                used.update(edges)
        fixed.append(keep)
    return fixed,used


def search(entry,rng,trials,conflicts):
    n,q = entry['players'],entry['tables']
    rounds = orbit_rounds(entry) if isinstance(entry['rounds'],int) else entry['rounds']
    roster = list(range(1,n+1))
    counts = Counter(e for r in rounds for e in meetings(r))
    duplicates = [e for e,count in counts.items() if count > 1]
    absent = sorted(set(combinations(roster,2)) - counts.keys())
    leave_size = comb(n,2)-sum(sum(comb(len(g),2) for g in r) for r in rounds)
    if leave_size < 0:
        raise ValueError('too many meetings for this roster')
    special = sorted(set(p for edge in duplicates+absent for p in edge))
    started = monotonic()
    for i in range(trials):
        if i%4 == 3:
            fixed,used = thaw(rounds,rng.choice([q-2,q-3,q-4]),rng)
        else:
            mobile = {rng.choice(e) for e in duplicates}
            mobile.update(rng.sample(special,min(len(special),rng.randrange(1,4))))
            mobile.update(rng.sample(roster,rng.randrange(1,5)))
            fixed,used = focused(rounds,mobile,rng.randrange(2),rng)
        potential = absent
        if i%5 == 4:
            others = [e for e in counts if e not in used and e not in duplicates]
            potential = absent+rng.sample(others,min(len(others),5))
        leave = set(rng.sample(potential,leave_size))
        result = replacement(n,q,rounds,fixed,used,conflicts,leave)
        if result:
            print(f'Exact completion at trial {i+1} after {monotonic()-started:.1f}s.',flush=True)
            return result
        if (i+1)%200 == 0:
            print(f'{i+1} sampled leaves and neighborhoods in {monotonic()-started:.1f}s.',flush=True)
    return None


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidate',type=Path)
    p.add_argument('--trials',type=int,default=300)
    p.add_argument('--seed',type=int,default=26)
    p.add_argument('--conflicts',type=int,default=2500)
    args = p.parse_args()
    item = search(json.loads(args.candidate.read_text(encoding='utf-8')),random.Random(args.seed),
                  args.trials,args.conflicts)
    if item:
        save(item)
    else:
        print('No exact completion in the sampled neighborhoods.')
