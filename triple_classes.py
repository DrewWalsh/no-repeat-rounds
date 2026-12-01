"""Try eight rounds on 29 by prescribing the triple partitions met by five strangers."""

import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
from time import monotonic

from construct import develop, save
from verify import verify


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def candidates(classes):
    people = 24
    all_pairs = {e:i for i,e in enumerate(combinations(range(people),2))}
    neighbours = [((1 << people)-1)^(1 << i) for i in range(people)]
    tables = []
    for partition in classes:
        one = []
        for group in partition:
            group = [p-1 for p in group]
            mask = sum(1 << p for p in group)
            for p in group:
                neighbours[p] &= ~mask
            one.append(mask)
        tables.append(one)

    def cliques(eligible, left, mask):
        if not left:
            yield mask
            return
        while eligible.bit_count() >= left:
            one = eligible & -eligible
            i = one.bit_length()-1
            eligible ^= one
            yield from cliques(eligible & neighbours[i],left-1,mask | one)

    roster = (1 << people)-1
    large_small = defaultdict(list)
    for large in cliques(roster,5,0):
        for small in cliques(roster^large,4,0):
            large_small[large | small].append((large,small))

    def choose(classes_used, free, selected):
        if classes_used == 5:
            for big,small in large_small.get(free,()):
                pairs = tuple(40+all_pairs[e] for block in (big,small) for e in combinations(bits(block),2))
                yield selected,pairs,big,small
            return
        for i,block in enumerate(tables[classes_used]):
            if block & free == block:
                yield from choose(classes_used+1,free^block,selected+(8*classes_used+i,))
    return list(choose(0,roster,()))


def schedule(classes):
    possible = candidates(classes)
    cover = [0]*(40+276)
    for i,(triples,pairs,_,_) in enumerate(possible):
        for k in triples+pairs:
            cover[k] |= 1 << i
    masks = []
    for triples,pairs,_,_ in possible:
        overlap = 0
        for k in triples+pairs:
            overlap |= cover[k]
        masks.append((sum(1 << t for t in triples),overlap))
    nodes = 0
    def pick(missing,available):
        nonlocal nodes
        nodes += 1
        if not missing:
            return ()
        options = min((available & cover[t] for t in bits(missing)),key=int.bit_count)
        for i in bits(options):
            used,blocked = masks[i]
            tail = pick(missing^used,available & ~blocked)
            if tail is not None:
                return (i,)+tail
        return None
    chosen = pick((1 << 40)-1,(1 << len(possible))-1)
    if chosen is None:
        return None,len(possible),nodes
    rounds = []
    for i in chosen:
        t,_,big,small = possible[i]
        groups = [classes[s][j%8]+[25+s] for s,j in enumerate(t)]
        rounds.append(groups+[[p+1 for p in bits(small)],[p+1 for p in bits(big)]])
    entry = dict(players=29,tables=7,rounds=rounds,
                 construction='Five mutually unacquainted participants meet five prescribed partitions of 24 people into triples.')
    verify(entry)
    return entry,len(possible),nodes


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('triple_system',type=Path,help='a validated 24-person schedule with triples')
    p.add_argument('--limit',type=int)
    args = p.parse_args()
    seed = json.loads(args.triple_system.read_text(encoding='utf-8'))
    cyclic = isinstance(seed['rounds'],int) and 'starter' in seed and not seed.get('fixedRounds')
    base = develop(seed) if isinstance(seed['rounds'],int) else seed
    verify(base)
    if (base['players'],base['tables']) != (24,8):
        p.error('expected 24 people at eight tables')
    r = len(base['rounds'])
    total = max_rounds = visits = 0
    start = monotonic()
    for indices in combinations(range(r),5):
        if cyclic and indices != min(tuple(sorted((i+k)%r for i in indices)) for k in range(r)):
            continue
        s,count,nodes = schedule([base['rounds'][i] for i in indices])
        total += 1
        visits += nodes
        max_rounds = max(max_rounds,count)
        if s:
            save(s)
            print('Eight rounds found using triple classes',indices,flush=True)
            break
        if args.limit and total >= args.limit:
            break
    print(f'{total} sets of classes, at most {max_rounds} candidate rounds, '
          f'{visits} cover nodes in {monotonic()-start:.2f}s.',flush=True)
