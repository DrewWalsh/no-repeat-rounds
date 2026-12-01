"""Test nine rounds for 26 people under a fixed-point-free action on rounds of order three."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement, permutations, product
from time import monotonic

from check_rotations import admits_clique


def anchor_partitions():
    # Each string lists which Q-starter contains the members of a P-starter.
    parts = [tuple(combinations_with_replacement(range(3),n)) for n in (2,3,3)]
    for small in (0,1):
        sizes = tuple(2 if i==small else 3 for i in range(3))
        for blocks in product(*parts):
            q = sum(blocks,())
            if tuple(q.count(i) for i in range(3)) == sizes:
                yield small,q


@lru_cache(None)
def shapes(p,q,small):
    occupied = []
    for r in range(3):
        pieces = 3-(p==r)-(q==r)
        options = [cells for cells in combinations_with_replacement(range(5),pieces)
                   if len(cells)-len(set(cells))<=1]
        occupied.append(options)
    rows = []
    for ordinary in product(*occupied):
        if sum(len(cells)-len(set(cells)) for cells in ordinary)!=1:
            continue
        short_visits = (p==0)+(q==small)
        for r,cells in enumerate(ordinary):
            short_visits += sum(t<2-(r==0)-(r==small) for t in cells)
        if short_visits!=2:
            continue
        counts = tuple(cells.count(t) for cells in ordinary for t in range(5))
        once = sum(1<<i for i,n in enumerate(counts) if n)
        twice = sum(1<<i for i,n in enumerate(counts) if n==2)
        inversions = sum(1<<i for i in range(14) if i%5!=4 and counts[i]<counts[i+1])
        unequal = sum(1<<i for i in range(14) if i%5!=4 and counts[i]!=counts[i+1])
        cells = tuple(group + ((5,) if p==r else ()) + ((6,) if q==r else ())
                      for r,group in enumerate(ordinary))
        rows.append((once,twice,counts,inversions,unequal,cells))
    return tuple(rows)


def overlap(a,b):
    return ((a[0]&b[0]).bit_count()+(a[0]&b[1]).bit_count()
            +(a[1]&b[0]).bit_count()+(a[1]&b[1]).bit_count())


@lru_cache(maxsize=4096)
def tracks(cells):
    # A bit describes the actual table occupied in one of the nine rounds.
    orders = [sorted(set(permutations(group))) for group in cells]
    p_round = next(r for r,group in enumerate(cells) if 5 in group)
    orders[p_round] = [seq for seq in orders[p_round] if seq[0]==5]
    options = []
    for chosen in product(*orders):
        people = [0]*3
        for r,seq in enumerate(chosen):
            for shift in range(3):
                for x,t in enumerate(seq):
                    people[(x+shift)%3] |= 1 << (7*(3*r+shift)+t)
        options.append(tuple(people))
    return tuple(options)


def check(small,q_groups):
    p_groups = (0,0,1,1,1,2,2,2)
    labels = sorted(zip(p_groups,q_groups),key=lambda pq:(len(shapes(*pq,small)),pq))
    domains = [shapes(p,q,small) for p,q in labels]
    capacity = tuple(3 if t<2-(r==0)-(r==small) else 4 for r in range(3) for t in range(5))
    tied = sum(1<<i for i in range(14) if i%5!=4 and capacity[i]==capacity[i+1])
    targets = [[3-(p==other_p)-(q==other_q) for other_p,other_q in labels] for p,q in labels]
    last = {row[2]:row for row in domains[-1]}
    counts = Counter()

    def choose(chosen,choices,left,ties):
        depth = len(chosen)
        if depth==7:
            tail = last.get(left)
            if tail is None or tail[3]&ties:
                return
            if any(overlap(row,tail)!=targets[i][7] for i,row in enumerate(chosen)):
                return
            counts['occupancies'] += 1
            if admits_clique([tracks(row[5]) for row in chosen+(tail,)]):
                raise ValueError('A compatible nine-round arrangement exists')
            return
        for row in choices[0]:
            if row[3]&ties:
                continue
            rest = tuple(a-b for a,b in zip(left,row[2]))
            if min(rest)<0 or max(rest)>2*(7-depth):
                continue
            allowed = []
            for j,domain in enumerate(choices[1:],depth+1):
                matches = [b for b in domain if overlap(row,b)==targets[depth][j]]
                if not matches:
                    break
                allowed.append(matches)
            else:
                choose(chosen+(row,),allowed,rest,ties & ~row[4])
    choose((),domains[:-1],capacity,tied)
    return counts['occupancies']


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',type=int,help='one zero-based anchor layout')
    args = parser.parse_args()
    start = monotonic()
    cases = total = 0
    for i,(small,q_groups) in enumerate(anchor_partitions()):
        if args.case is None or args.case==i:
            total += check(small,q_groups)
            cases += 1
    if not cases:
        parser.error('anchor layout outside the enumerated range')
    print(f'{cases} anchor layouts, {total} full occupancies, no compatible labels '
          f'({monotonic()-start:.1f}s).')
