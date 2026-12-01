"""Search three cyclic starter rounds with the unique missing pair fixed."""

import argparse
from itertools import combinations
import json
import random
from time import monotonic

from construct import HERE,develop,save
from orbit_cover import complete


CYCLES = [3]*8+[1,1]
FIRST = ((0,1),(2,3,4),(5,6,7))


def held_tables(rng):
    # 25 and 26 never meet. Each meets every three-person orbit exactly once
    # across the three starters. Their table sizes across the starters are 3,4,4.
    short_round = rng.randrange(2)
    sizes = [3]*3
    sizes[short_round] = 2
    species = list(range(8))
    rng.shuffle(species)
    split = [species[:sizes[0]], species[sizes[0]:sizes[0]+sizes[1]], species[sizes[0]+sizes[1]:]]
    held = []
    for r,(first,second) in enumerate(zip(FIRST,split)):
        left = [25]+[3*a+1 for a in first]
        right = [26]+[3*a+1+rng.randrange(int(a in first),3) for a in second]
        held.append([left,right])
    return held


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed',type=int,default=2607)
    parser.add_argument('--samples',type=int,default=100)
    parser.add_argument('--nodes',type=int,default=12000)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    visited = closed = skipped = 0
    start = monotonic()
    for i in range(args.samples):
        fixed = held_tables(rng)
        solution,nodes,exhausted = complete(CYCLES,3,7,fixed,args.nodes)
        visited += nodes
        closed += exhausted and nodes > 0
        skipped += nodes == 0
        if solution:
            cert = dict(players=26,tables=7,rounds=9,period=3,cycles=CYCLES,starters=solution)
            item = develop(cert)
            (HERE/'starters/26-7-9.json').write_text(json.dumps(cert,indent=2)+'\n',encoding='utf-8')
            save(item)
            print('Verified nine-round witness on sample',i+1,flush=True)
            break
        if (i+1)%50 == 0:
            print(f'{i+1} samples, {closed} completed exclusions, {skipped} incompatible fixed blocks, '
                  f'{visited} nodes in {monotonic()-start:.1f}s.',flush=True)
