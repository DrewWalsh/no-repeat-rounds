"""Try multiple cyclic symmetry types. Each search stops at its move budget."""

import argparse
import json
import math
from pathlib import Path
import subprocess

from construct import HERE, develop, save


def cycle_types(n, r, top=None):
    if not n:
        yield ()
        return
    for length in range(min(n, top or r), 0, -1):
        if r % length:
            continue
        for rest in cycle_types(n-length, r, length):
            yield (length,)+rest


def eligible(cycles, n, q, r):
    k, big = divmod(n, q)
    needed = big*math.comb(k+1, 2) + (q-big)*math.comb(k, 2)
    usable = sum((a-1)//2 for a in cycles if a == r)
    for i, a in enumerate(cycles):
        usable += sum(math.gcd(a,b) for b in cycles[:i] if math.lcm(a,b) == r)
    if usable < needed:
        return False
    # Every participant needs at least r(k-1) different partners. Only pairs
    # with full orbit can occur, and opposite players in an even cycle cannot meet.
    for i, a in enumerate(cycles):
        partners = a-1-(a%2 == 0) if a == r else 0
        partners += sum(b for j,b in enumerate(cycles) if i != j and math.lcm(a,b) == r)
        if partners < r*(k-1):
            return False
    return True


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('players', 'tables', 'rounds'):
        p.add_argument(name, type=int)
    p.add_argument('--steps', type=int, default=2_000_000)
    p.add_argument('--passes', type=int, default=1)
    p.add_argument('--seed', type=int, default=709)
    p.add_argument('--types', action='store_true')
    a = p.parse_args()
    types = [c for c in cycle_types(a.players,a.rounds) if eligible(c,a.players,a.tables,a.rounds)]
    if a.types:
        for row in types:
            print(row)
        raise SystemExit
    print(f'{len(types)} available cycle types', flush=True)
    best = math.inf
    for run in range(a.passes):
        for index, cycles in enumerate(types):
            seed = a.seed + run*len(types)+index
            command = ['node',str(HERE/'orbit-search.mjs'),str(a.tables),str(a.rounds),
                       ','.join(map(str,cycles)),str(seed),str(a.steps)]
            found = json.loads(subprocess.check_output(command, text=True))
            conflict = found['remainingConflicts']
            if conflict < best:
                best = conflict
                print(f'pass {run}, {cycles}, seed {seed}, remaining conflicts {best}', flush=True)
            if conflict == 0:
                item = develop(found)
                path = HERE/'starters'/f'{a.players}-{a.tables}-{a.rounds}.json'
                path.parent.mkdir(exist_ok=True)
                if not path.exists():
                    path.write_text(json.dumps(found,indent=2)+'\n',encoding='utf-8')
                save(item)
                raise SystemExit
    print(f'No witness in this run. Smallest observed conflict count {best}.')
