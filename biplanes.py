"""Orient the cycles of a biplane residual and verify the resulting seating if possible."""

import argparse
from itertools import combinations
import json
from pathlib import Path

from construct import save, schedule_from_words


def cyclic(order, block):
    return [frozenset((x+t)%order for x in block) for t in range(order)]


def validate(blocks):
    v = len(blocks)
    k = len(blocks[0])
    if v != 1+k*(k-1)//2 or any(len(b) != k for b in blocks):
        raise ValueError('incorrect biplane parameters')
    points = sorted(set().union(*blocks))
    if len(points) != v or any(sum(x in b for b in blocks) != k for x in points):
        raise ValueError('incorrect point count or replication')
    if any(len(a & b) != 2 for a,b in combinations(blocks,2)):
        raise ValueError('two blocks do not have exactly two common points')
    if any(sum(x in b and y in b for b in blocks) != 2 for x,y in combinations(points,2)):
        raise ValueError('two points do not have exactly two common blocks')
    return points


def orientation(blocks, distinguished, points):
    fixed = sorted(blocks[distinguished])
    label = {p:i for i,p in enumerate(fixed)}
    outside = [p for p in points if p not in label]
    edges = [None if j == distinguished else tuple(sorted(label[p] for p in b if p in label))
             for j,b in enumerate(blocks)]
    directions, cycles = [], 0
    for p in outside:
        nbr = [set() for _ in fixed]
        for j,b in enumerate(blocks):
            if p in b:
                a,c = edges[j]
                nbr[a].add(c)
                nbr[c].add(a)
        if any(len(n) != 2 for n in nbr):
            raise ArithmeticError('a residual point must trace a two-factor')
        unused = set(range(len(fixed)))
        row = {}
        while unused:
            start = min(unused)
            prev,cur = start,min(nbr[start])
            while True:
                unused.remove(prev)
                key = tuple(sorted((prev,cur)))
                row[key] = (int(prev>cur),cycles)
                if cur == start:
                    break
                prev,cur = cur,next(iter(nbr[cur]-{prev}))
            cycles += 1
        directions.append(row)

    basis = {}
    equations = []
    for i,j in combinations(range(len(directions)),2):
        common = directions[i].keys() & directions[j].keys()
        if len(common) != 2:
            raise ArithmeticError('two residual people must share exactly two edges')
        mask, rhs = 0,1
        for edge in common:
            for row in (directions[i],directions[j]):
                sign,cycle = row[edge]
                mask ^= 1 << cycle
                rhs ^= sign
        equations.append((mask,rhs))
        provenance = 1 << (len(equations)-1)
        while mask:
            pivot = mask.bit_length()-1
            if pivot not in basis:
                basis[pivot] = mask,rhs,provenance
                break
            other,value,support = basis[pivot]
            mask ^= other
            rhs ^= value
            provenance ^= support
        else:
            if rhs:
                support = [k for k in range(len(equations)) if provenance & (1 << k)]
                check_lhs,check_rhs = 0,0
                for k in support:
                    check_lhs ^= equations[k][0]
                    check_rhs ^= equations[k][1]
                assert (check_lhs,check_rhs) == (0,1)
                return None,support

    flips = 0
    for pivot,(mask,rhs,_) in sorted(basis.items()):
        if (mask & flips).bit_count()%2 != rhs:
            flips |= 1 << pivot
    assert all((mask & flips).bit_count()%2 == rhs for mask,rhs in equations)
    words = []
    for row in directions:
        forward,backward = [-1]*len(fixed),[-1]*len(fixed)
        for (a,b),(sign,cycle) in row.items():
            if sign ^ ((flips >> cycle)&1):
                a,b = b,a
            forward[a],backward[b] = b,a
        for f in (forward,backward):
            assert sorted(f) == list(range(len(fixed)))
            words.append([v-(v>i) for i,v in enumerate(f)])
    item = schedule_from_words(words,len(fixed)-1,'Cycle orientations of the residual of a verified biplane.')
    return item,None


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('design',help='Fano, quartic37, or JSON file consisting of a list of blocks')
    p.add_argument('--all',action='store_true',help='check each choice of distinguished block')
    p.add_argument('--save',action='store_true',help='save a longer fully validated seating')
    args = p.parse_args()
    if args.design == 'Fano':
        blocks = cyclic(7,{0,3,5,6})
    elif args.design == 'quartic37':
        blocks = cyclic(37,{pow(x,4,37) for x in range(1,37)})
    else:
        blocks = [frozenset(b) for b in json.loads(Path(args.design).read_text(encoding='utf-8'))]
    points = validate(blocks)
    rejected = []
    for r in range(len(blocks) if args.all else 1):
        item,support = orientation(blocks,r,points)
        if item:
            print(f'Block {r}: verified {len(item["rounds"])} rounds for {item["players"]} people.')
            if args.save:
                save(item)
            break
        rejected.append(len(support))
    else:
        print(f'{len(rejected)} residuals excluded by checked binary contradictions. '
              f'Contradiction sizes: {sorted(set(rejected))}.')
