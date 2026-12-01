"""Count edge partitions of the complete graph on six vertices."""

from itertools import combinations


def matchings(vertices):
    if not vertices:
        yield frozenset()
        return
    first, *others = vertices
    for partner in others:
        for rest in matchings(tuple(x for x in others if x != partner)):
            yield rest | {(first, partner)}


if __name__ == '__main__':
    all_matches = tuple(matchings(tuple('ABCDEF')))
    factorizations = [frozenset(f) for f in combinations(all_matches, 5)
                      if len(set().union(*f)) == 15]
    overlaps = [len(a & b) for a, b in combinations(factorizations, 2)]
    assert len(all_matches) == 15 and len(factorizations) == 6 and overlaps == [1]*15
    print('15 perfect matchings, 6 one-factorizations, all 15 pairs overlap in one matching.')
