"""Independently expand candidate rows and count actual common tables."""

import argparse
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from time import monotonic


def regular_action(name):
    if name in ('C7', 'C8'):
        n = int(name[1])
        return tuple(tuple((x+g) % n for x in range(n)) for g in range(n))
    # Left multiplication by i and j on 1,i,j,k,-1,-i,-j,-k.
    generators = ((1,4,3,6,5,0,7,2), (2,7,4,1,6,3,0,5))
    orbit = {tuple(range(8))}
    todo = list(orbit)
    while todo:
        f = todo.pop()
        for g in generators:
            nxt = tuple(g[x] for x in f)
            if nxt not in orbit:
                orbit.add(nxt)
                todo.append(nxt)
    assert len(orbit) == 8
    return tuple(sorted(orbit))


def small_actions(group, size):
    # Find all partitions into equal-sized translates of a set containing
    # the identity, then permute the parts by the original action.
    for tail in combinations(range(1,8), 8//size-1):
        part = (0,)+tail
        parts = sorted({tuple(sorted(f[x] for x in part)) for f in group})
        if len(parts) != size or len(set().union(*parts)) != 8:
            continue
        yield tuple(tuple(parts.index(tuple(sorted(f[x] for x in block))) for block in parts)
                    for f in group)


def tracks(initial, action):
    # Bit 7*r+t is set when the person is at table t in round r.
    people = [0]*len(initial)
    for r, f in enumerate(action):
        for i,t in enumerate(initial):
            people[f[i]] |= 1 << (7*r+t)
    return tuple(people)


def compatible(a, b):
    return all((x & y).bit_count() < 2 for x in a for y in b)


@lru_cache(maxsize=None)
def rows(shape, name, shorts, anchored):
    action = regular_action(name)
    seats = tuple(t for t, count in enumerate(shape) for _ in range(count))
    if anchored and name != 'C7':
        assert seats[0] == 0 and shape[0] == 1
    # Every allocation is a permutation of this multiset. We can fix one
    # participant in the first occupied table wherever translations allow it.
    orders = set(permutations(seats[1:] if anchored else seats))
    result = []
    for tail in sorted(orders):
        seating = ((seats[0],)+tail) if anchored else tail
        people = tracks(seating, action)
        if any((x & y).bit_count() >= 2 for x,y in combinations(people,2)):
            continue
        if name == 'C7':
            people = tuple(x | (1 << (49+i)) for i,x in enumerate(people))
        if compatible(people, shorts):
            result.append(people)
    return tuple(result)


def admits_clique(families):
    # Incrementally intersect compatible domains. No group differences or
    # assumptions about an unused partner enter this test.
    if not families:
        return True
    if any(not f for f in families):
        return False
    family, *others = sorted(families, key=len)
    for candidate in family:
        remaining = []
        for other in others:
            allowed = [row for row in other if compatible(candidate, row)]
            if not allowed:
                break
            remaining.append(allowed)
        else:
            if admits_clique(remaining):
                return True
    return False


def shapes29(short):
    # Distribute the eight members of one regular orbit. In the five tables
    # with short participants it must meet exactly the size of each short
    # orbit. No restriction on differences or intersections is imposed here.
    candidates = []
    for small in product(range(4), repeat=5):
        i = 0
        for s in short:
            if sum(small[i:i+s]) != s:
                break
            i += s
        else:
            candidates.extend(small+(x,3-x) for x in range(4))
    candidates = sorted(candidates)
    allowed = set(candidates)
    for a,b in combinations_with_replacement(candidates,2):
        c = tuple(z-x-y for x,y,z in zip(a,b,(3,3,3,3,3,5,4)))
        if b <= c and c in allowed:
            yield a,b,c


def check29(name):
    group = regular_action(name)
    count = tested = 0
    for short in ((1,4),(1,2,2),(1,1,1,2),(1,1,1,1,1)):
        for actions in product(*(small_actions(group,s) for s in short)):
            first = 0
            shorts = ()
            for s,action in zip(short,actions):
                shorts += tracks(tuple(range(first,first+s)), action)
                first += s
            for shape in shapes29(short):
                count += 1
                families = [rows(s,name,shorts,True) for s in shape]
                if all(families):
                    tested += 1
                    if admits_clique(families):
                        raise ValueError(f'29 players: a feasible {name} schedule exists')
    return count, tested


def check35():
    # The eleven occupancy profiles come from thirty_five.py. Check the
    # completion step directly, including all seven tables of the fixed round.
    from thirty_five import profiles
    count = tested = 0
    for shape in profiles():
        count += 1
        families = [rows(s,'C7',(),i==0) for i,s in enumerate(shape)]
        if all(families):
            tested += 1
            if admits_clique(families):
                raise ValueError('35 players: a feasible C7 schedule exists')
    return count, tested


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('groups', choices=('C8','Q8','C7'), nargs='+')
    args = p.parse_args()
    for name in args.groups:
        start = monotonic()
        count, tested = check35() if name == 'C7' else check29(name)
        print(f'{name}: {count} profiles including subgroup choices, {tested} with '
              f'nonempty individual rows; no compatible completion ({monotonic()-start:.1f}s).', flush=True)
