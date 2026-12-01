"""Build optimal mixed tables in two explicit frames with a 28-person hole."""

import argparse
import json
from math import comb
from pathlib import Path

from construct import HERE, save
from finite_field import field
from inflate import outer_classes
from verify import verify


def five_group_frame(weight):
    """Delete a point in the affine plane of order four, then inflate its 15 remaining points."""
    plane = list(outer_classes(2))
    holes = [next(line for line in lines if 0 in line) for lines in plane]
    positions = {p:3*g+j for g,line in enumerate(holes) for j,p in enumerate(x for x in line if x)}
    subtract,multiply = field(weight)
    for lines,hole in zip(plane,holes):
        for slope in range(weight):
            result = []
            for line in lines:
                if line==hole:
                    continue
                for intercept in range(weight):
                    result.append([weight*positions[p]+subtract(intercept,multiply(j,slope))
                                   for j,p in enumerate(line)])
            yield result


def incomplete(weight):
    if weight not in (8,9):
        raise ValueError('the two explicit frames use weights eight and nine')
    from maximal_arc import arc28
    from construct import schedule_from_words
    complete = schedule_from_words(arc28(),7,'The 28-point maximal arc.')['rounds']
    size = 3*weight
    shared = 28-size
    common_names = complete[0][0][:shared]
    private_names = sorted(set(range(1,29))-set(common_names))
    frame = iter(five_group_frame(weight))
    partial,full = [],[]
    last = []
    for group in range(5):
        # Four shared names occupy one table in a separate class. With a single
        # shared name every local class is used with a frame class.
        local = complete[1:] if shared==4 else complete
        names = {p:15*weight+j for j,p in enumerate(common_names)}
        names.update({p:group*size+j for j,p in enumerate(private_names)})
        for rd in local:
            outside = next(frame)
            if group==0:
                partial.append(outside)
            else:
                full.append(outside+[[names[p] for p in table] for table in rd])
        if shared==4 and group:
            last.extend([[names[p] for p in table] for table in complete[0][1:]])
    if last:
        partial.append(last)
    return partial,full


def lift(seed,weight):
    verify(seed)
    n = seed['players']
    if seed['tables']!=7 or not 21<=n<=28 or len(seed['rounds'])<9:
        raise ValueError('expected a nine-round seed on 21 through 28 people at seven tables')
    partial,full = incomplete(weight)
    size,shared = 3*weight,28-3*weight

    def person(raw):
        if raw >= 15*weight:
            return raw-15*weight+1
        if raw < size:
            hole_label = shared+raw+1
            return hole_label if hole_label<=n else 0
        return n+raw-size+1

    def table(raw):
        return [label for p in raw if (label:=person(p))]

    rounds = [[table(t) for t in rd]+[list(t) for t in local]
              for rd,local in zip(partial,seed['rounds'][:9],strict=True)]
    rounds.extend([[table(t) for t in rd] for rd in full])
    result = dict(players=n+12*weight,tables=(28+12*weight)//4,rounds=rounds,
                  construction=f'A five-group frame inflated by {weight}, with a {n}-person seating in its hole.')
    assert len(rounds)==9+4*weight
    assert comb(result['players'],2)-verify(result)==comb(28-n,2)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed',type=Path)
    parser.add_argument('weight',type=int,choices=(8,9))
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    item=lift(json.loads(args.seed.read_text(encoding='utf-8')),args.weight)
    print(f"{item['players']} people, {item['tables']} tables, {len(item['rounds'])} rounds, {verify(item)} distinct pairs.")
    if args.output:
        save(item,args.output)
