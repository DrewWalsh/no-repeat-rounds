"""Lift a nine-round seven-table seating into affine families of larger rooms."""

import argparse
from itertools import product
import json
from math import comb
from pathlib import Path

from construct import HERE, save, schedule_from_words
from finite_field import field
from verify import verify


def outer_classes(dimension):
    """Parallel classes of four-point lines in an affine space over GF(4)."""
    add, mul = field(4)  # Addition and subtraction coincide in characteristic two.
    points = list(product(range(4),repeat=dimension))
    ids = {point:i for i,point in enumerate(points)}
    for direction in points:
        if next((x for x in direction if x),0) != 1:
            continue
        used,lines = set(),[]
        for i,point in enumerate(points):
            if i in used:
                continue
            line = tuple(ids[tuple(add(x,mul(t,y)) for x,y in zip(point,direction))]
                         for t in range(4))
            used.update(line)
            lines.append(line)
        yield lines


def transversal():
    """28 parallel classes of a transversal design on four groups of 28."""
    add,mul = field(4)
    for a,h in product(range(4),range(7)):
        groups = []
        for b,k in product(range(4),range(7)):
            groups.append(tuple(7*add(b,mul(j,a)) + (k+j*h)%7 for j in range(4)))
        yield groups


def lift(seed,dimension):
    verify(seed)
    n = seed['players']
    if seed['tables'] != 7 or not 21 <= n <= 28 or len(seed['rounds']) < 9 or dimension < 1:
        raise ValueError('expected a seven-table seed of 21–28 people with nine rounds and a positive dimension')
    u = 4**dimension
    hole = 28-n
    catalogue = json.loads((HERE/'designs/unitals28.json').read_text(encoding='utf-8'))
    regular = schedule_from_words([tuple(map(int,w)) for w in catalogue['resolutions'][0]['words']],
                                  7,'A complete 28-person resolution.',catalogue['doi'])
    rounds = []
    for r in range(9):
        groups = [list(g) for g in seed['rounds'][r]]
        for layer in range(1,u):
            groups.extend([[n+28*(layer-1)+p for p in table] for table in regular['rounds'][r]])
        rounds.append(groups)
    labels = [list(range(1,n+1)) + [0]*hole]
    labels += [list(range(n+28*i+1,n+28*(i+1)+1)) for i in range(u-1)]
    cross = list(transversal())
    for lines in outer_classes(dimension):
        for class_ in cross:
            groups = []
            for layers in lines:
                for block in class_:
                    people = [labels[layer][pos] for layer,pos in zip(layers,block)]
                    groups.append([p for p in people if p])
            rounds.append(groups)
    result = dict(players=28*u-hole,tables=7*u,rounds=rounds,
                  construction=f'Affine inflation of a {n}-person seating with groups of 28 over GF(4) × GF(7).')
    pairs = verify(result)
    assert len(rounds) == (28*u-1)//3
    assert comb(result['players'],2)-pairs == comb(hole,2)
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('seed',type=Path)
    p.add_argument('dimension',type=int)
    p.add_argument('--output',type=Path)
    args = p.parse_args()
    item = lift(json.loads(args.seed.read_text(encoding='utf-8')),args.dimension)
    print(item['players'],'people,',item['tables'],'tables,',len(item['rounds']),'verified rounds.')
    if args.output:
        save(item,args.output)
