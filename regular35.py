"""Check the 36 possible occupancy rows for a regular eight-round action on 35 people."""

from itertools import product


def dot(left, right):
    return sum(x*y for x,y in zip(left,right,strict=True))


def candidates():
    # The fixed short participant must meet every long orbit once. Across
    # the other two short-participant tables every long orbit occurs twice.
    for b in range(3):
        for rest in product(range(4), repeat=4):
            row = (1, b, 2-b, *rest)
            if sum(row) == 8 and dot(row,row) == 14:
                yield row


if __name__ == '__main__':
    rows = list(candidates())
    twins = [(a,b) for a in rows for b in rows if dot(a,b) == 7]
    triples = [(a,b,c) for a,b in twins for c in rows if dot(a,c) == dot(b,c) == 8]
    print(f'{len(rows)} rows, {len(twins)} ordered twin pairs, {len(triples)} possible triples.')
    assert (len(rows),len(twins),len(triples)) == (36,192,0)
