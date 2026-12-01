"""Check the small-table identities against actual names and integer partitions."""

from itertools import combinations

from construct import affine, schedule_from_words
from verify import verify


def partitions(total, minimum=1):
    if total == 0:
        yield ()
        return
    for first in range(minimum, total + 1):
        for rest in partitions(total - first, first):
            yield (first,) + rest


def check_seating(item):
    verify(item)
    q, n, rounds = item['tables'], item['players'], item['rounds']
    assert len(rounds) == q + 1
    t = q + 1 - (q*q - n)
    people = set(range(1, n + 1))
    met = {p: {p} for p in people}
    small = {}
    for r, groups in enumerate(rounds):
        for g, table in enumerate(groups):
            assert len(table) in (q-1, q)
            if len(table) == q-1:
                small[r, g] = set(table)
            for p in table:
                met[p].update(table)
    absent = {p: people - met[p] for p in people}
    neighbors = {u: {v for v in small if u[0] != v[0] and small[u].isdisjoint(small[v])}
                 for u in small}
    shapes = set()
    for u, others in neighbors.items():
        assert len(others) == q
        for v in small.keys() - others - {u}:
            assert len(others & neighbors[v]) <= 1
        unassigned = set(others)
        sizes = []
        counted = 0
        while unassigned:
            first = next(iter(unassigned))
            component = {first} | (others & neighbors[first])
            assert component <= unassigned
            assert all(b in neighbors[a] for a,b in combinations(component, 2))
            unassigned -= component
            sizes.append(len(component))
            for v in component:
                missed = sum(len(absent[p] & small[v]) for p in small[u])
                assert missed == q - len(component)
                counted += missed
        k = [len(absent[p] & small[u]) for p in people - small[u]]
        assert max(k) <= t and sum(k) == q-t
        assert counted == sum(x*(x+1) for x in k)
        assert counted == sum(a*(q-a) for a in sizes)
        shapes.add(tuple(sorted(sizes)))
    return shapes


def boundary(q, h):
    if h == 1:
        words = affine(q, 1)
    else:
        assert (q,h) == (3,3)
        # Four rounds from a five-round round robin, written independently
        # of the directed-cycle construction used by perfect_matching.py.
        rounds = [
            [[1,6],[2,5],[3,4]], [[1,5],[6,4],[2,3]],
            [[1,4],[5,3],[6,2]], [[1,3],[4,2],[5,6]]
        ]
        return dict(players=6, tables=3, rounds=rounds)
    return schedule_from_words(words, q, 'Affine plane with one point removed.')


if __name__ == '__main__':
    for q in (3,4,5,7,8,9):
        assert check_seating(boundary(q,1)) == {(q,)}
    assert check_seating(boundary(3,3)) == {(1,2)}
    total = 0
    for q in range(3,31):
        for sizes in partitions(q):
            deficit = sum(a*(q-a) for a in sizes)
            for t in range(1,q):
                if min(sizes) >= t and 0 < deficit <= (t+1)*(q-t):
                    assert t == 1 and sizes == (1,q-1), (q,t,sizes)
            total += 1
    print(f'Checked seven actual schedules and {total:,} neighborhood partitions for q = 3 through 30.')
