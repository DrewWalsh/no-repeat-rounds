"""Enumerate what an involution of nine rounds on 26 people can fix."""

from functools import lru_cache
from itertools import combinations, combinations_with_replacement
from math import comb


def round_shapes(fixed):
    """Numbers of fixed occupants at invariant triples and quadruples."""
    shapes = []
    for t in (0, 2):
        for u in (1, 3, 5):
            for triples in combinations_with_replacement((1, 3), t):
                for fours in combinations_with_replacement((0, 2, 4), u):
                    seats = triples + fours
                    if sum(seats) == fixed:
                        twins = (3*t + 4*u - fixed)//2
                        meetings = sum(comb(k, 2) for k in seats)
                        shapes.append((twins, meetings, sum(triples), triples, fours))
    return sorted(shapes)


def inventories(fixed, rounds, swaps):
    if not swaps and fixed < 2:
        return []
    shapes = round_shapes(fixed)
    small_visits = 2*fixed + (0 if swaps else 2)
    required_pairs = comb(fixed, 2) - (0 if swaps else 1)

    @lru_cache(None)
    def fill(start, left, twins, meetings, small):
        if twins < 0 or meetings < 0 or small < 0:
            return ()
        if left == 0:
            if twins or meetings or small % 2 or small > 2*(9-rounds):
                return ()
            return ((),)
        found = []
        for i in range(start, len(shapes)):
            pairs, contacts, visits = shapes[i][:3]
            for tail in fill(i, left-1, twins-pairs, meetings-contacts, small-visits):
                found.append((i,) + tail)
        return tuple(found)

    return [tuple(shapes[i] for i in choice) for choice in
            fill(0, rounds, (26-fixed)//2 - int(swaps), required_pairs, small_visits)]


@lru_cache(None)
def placements(fixed, triples, fours):
    """All distinct pair masks and small-table masks for the named fixed people."""
    pair_ids = {pair: i for i, pair in enumerate(combinations(range(fixed), 2))}
    result = set()
    sizes = [(k, True) for k in triples if k] + [(k, False) for k in fours if k]

    def seat(remaining, i, meetings, small):
        if i == len(sizes):
            result.add((meetings, small))
            return
        k, is_small = sizes[i]
        for group in combinations(sorted(remaining), k):
            pairs = sum(1 << pair_ids[pair] for pair in combinations(group, 2))
            visitors = sum(1 << p for p in group) if is_small else 0
            seat(remaining.difference(group), i+1, meetings | pairs, small | visitors)

    seat(set(range(fixed)), 0, 0, 0)
    return sorted(result)


def consistent(fixed, rounds, swaps, inventory):
    # If P and Q are fixed, give them names 0 and 1, whose pair has bit zero.
    target = (1 << comb(fixed, 2)) - 1
    if not swaps:
        target ^= 1
    owed = [3 if not swaps and p < 2 else 2 for p in range(fixed)]
    assignments = [placements(fixed, shape[3], shape[4]) for shape in inventory]

    def extend(i, meetings, visits):
        if i == rounds:
            return meetings == target and all(0 <= a-b <= 9-rounds and (a-b)%2 == 0
                                               for a, b in zip(owed, visits))
        for new_pairs, small in assignments[i]:
            if new_pairs & (meetings | ~target):
                continue
            updated = [count + ((small >> p) & 1) for p, count in enumerate(visits)]
            if any(a > b for a, b in zip(updated, owed)):
                continue
            if extend(i+1, meetings | new_pairs, updated):
                return True
        return False

    return extend(0, 0, [0]*fixed)


def census():
    survivors = []
    for swaps in (False, True):
        for rounds in (1, 3, 5, 7):
            for fixed in (0, 2, 4, 6):
                for shape in inventories(fixed, rounds, swaps):
                    if consistent(fixed, rounds, swaps, shape):
                        survivors.append((swaps, rounds, fixed, shape))
    return survivors


if __name__ == '__main__':
    rows = census()
    for swaps, rounds, fixed, shape in rows:
        print(f'P and Q swapped: {swaps}, fixed rounds: {rounds}, fixed people: {fixed}.')
        print('  (triples, quadruples):', [(r[3], r[4]) for r in shape])
    assert [(s, r, f) for s, r, f, _ in rows] == [
        (False, 1, 2), (False, 3, 2), (False, 3, 4)]
