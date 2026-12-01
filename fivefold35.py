"""Search all eight-round, 35-person schedules with a fivefold symmetry."""

from collections import Counter
from itertools import combinations, permutations

from construct import save
from verify import verify


def pairings(edges, remaining):
    if not remaining:
        yield ()
        return
    first, *rest = remaining
    for i, second in enumerate(rest):
        if set(edges[first]).isdisjoint(edges[second]):
            for tail in pairings(edges, rest[:i]+rest[i+1:]):
                yield ((first, second),)+tail


def starters(counts):
    """Assign all five labels, fixing the label in the first singleton at zero."""
    anchor = counts.index(1)
    seats = tuple(t for t, count in enumerate(counts) for _ in range(count))
    at = seats.index(anchor)
    for rest in sorted(set(permutations(seats[:at]+seats[at+1:]))):
        by_label = (anchor,)+rest
        cells = tuple(tuple(i for i, t in enumerate(by_label) if t == table)
                      for table in range(7))
        distances = [min(b-a, 5-(b-a)) for cell in cells for a,b in combinations(cell,2)]
        if len(set(distances)) == len(distances):
            yield cells


def differences(left, right):
    return [(b-a) % 5 for first,second in zip(left,right)
            for a in first for b in second]


def compatible(first, second):
    cells_a, fixed_a = first
    cells_b, fixed_b = second
    used = differences(cells_a, cells_b)
    used.extend((b-a) % 5 for a,b in zip(fixed_a,fixed_b) if a is not None and b is not None)
    return len(used) == len(set(used))


def candidates(edge, full, special):
    counts = tuple(int(t not in edge) for t in range(7))
    for cells in starters(counts):
        used = differences(special,cells)
        if len(set(used)) != len(used):
            continue
        for offsets in permutations(sorted(set(range(5))-set(used)),2):
            active = iter(offsets)
            yield cells, tuple(None if r == full else next(active) for r in range(3))


def select(families):
    if not families:
        return ()
    key = min(families, key=lambda i: len(families[i]))
    for row in families[key]:
        tail = {i: [other for other in options if compatible(row,other)]
                for i,options in families.items() if i != key}
        if all(tail.values()):
            solution = select(tail)
            if solution is not None:
                return ((key,row),)+solution
    return None


def expand(selected, special):
    rows = dict(selected)
    rows[6] = special,(0,0,0)
    rounds = []
    for shift in range(5):
        rounds.append([[5*i+(a+shift)%5+1 for i in range(7) for a in rows[i][0][t]]
                       for t in range(7)])
    for r in range(3):
        full = [i for i in rows if rows[i][1][r] is None]
        tables = [list(range(5*i+1,5*i+6)) for i in full]
        tables.extend([[5*i+(t+rows[i][1][r])%5+1 for i in rows if i not in full]
                       for t in range(5)])
        rounds.append(tables)
    item = dict(players=35, tables=7, rounds=rounds,
                construction='A fivefold symmetry on people and on five of the eight rounds.')
    verify(item)
    return item


def search():
    graphs = {
        'star and triangle': ((0,1),(0,2),(0,3),(4,5),(4,6),(5,6)),
        'tree': ((0,1),(0,2),(0,3),(3,4),(4,5),(4,6)),
    }
    for name,edges in graphs.items():
        counts = tuple(sum(t in edge for edge in edges)-1 for t in range(7))
        stats = Counter()
        for pairs in pairings(edges,list(range(6))):
            stats['pairings'] += 1
            for special in starters(counts):
                stats['special starters'] += 1
                families = {i:list(candidates(edges[i],r,special))
                            for r,pair in enumerate(pairs) for i in pair}
                if all(families.values()):
                    stats['nonempty domains'] += 1
                    found = select(families)
                    if found is not None:
                        return expand(found,special)
        print(name, dict(stats), flush=True)
    return None


if __name__ == '__main__':
    result = search()
    if result is None:
        print('Every case exhausted.')
    else:
        save(result)
