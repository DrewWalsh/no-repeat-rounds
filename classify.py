"""Classify small schedules by exhaustive enumeration using the standard library."""

import argparse
from functools import lru_cache
from itertools import combinations
from time import monotonic

from construct import save, schedule_from_words
from grids import candidate_groups, grids


def available_rounds(cells, q):
    n = len(cells)
    k, extra = divmod(n, q)
    groups = list(candidate_groups(cells, k))
    if extra:
        groups.extend(candidate_groups(cells, k+1))
    masks = [sum(1 << p for p in group) for group in groups]
    containing = [[g for g, group in enumerate(groups) if p in group] for p in range(n)]
    rounds = []

    def cover(remaining, large, chosen):
        if not remaining:
            if len(chosen) == q and not large:
                rounds.append(chosen)
            return
        p = (remaining & -remaining).bit_length()-1
        for g in containing[p]:
            big = len(groups[g]) > k
            if (big and not large) or (not big and q-len(chosen) == large):
                continue
            if masks[g] & remaining == masks[g]:
                cover(remaining ^ masks[g], large-big, chosen+(g,))
    cover((1 << n)-1, extra, ())
    return groups, rounds


def find_disjoint(groups, rounds, wanted):
    # Each bit of these inverted lists represents a candidate round.
    # Forbidding one pair discards every candidate in which that pair meets.
    pairs = sorted({pair for group in groups for pair in combinations(group, 2)})
    pair_id = {pair:i for i, pair in enumerate(pairs)}
    group_pairs = [tuple(pair_id[pair] for pair in combinations(group, 2)) for group in groups]
    incidence = [bytearray((len(rounds)+7)//8) for _ in pairs]
    for i, round_ in enumerate(rounds):
        byte, bit = divmod(i, 8)
        for g in round_:
            for e in group_pairs[g]:
                incidence[e][byte] |= 1 << bit
    forbidden = [int.from_bytes(bits, 'little') for bits in incidence]
    del incidence
    table_conflicts = []
    for included in group_pairs:
        bits = 0
        for e in included:
            bits |= forbidden[e]
        table_conflicts.append(bits)

    @lru_cache(maxsize=2048)
    def conflicts(i):
        bits = 0
        for g in rounds[i]:
            bits |= table_conflicts[g]
        return bits

    def extend(possible, need):
        if not need:
            return ()
        while possible:
            if possible.bit_count() < need:
                break
            bit = possible & -possible
            i = bit.bit_length()-1
            possible ^= bit
            subset = extend(possible & ~conflicts(i), need-1)
            if subset is not None:
                return (i,) + subset
        return None
    return extend((1 << len(rounds))-1, wanted)


def classify(n, q, r, case=None, count_only=False):
    start = monotonic()
    total_grids = 0
    for i, grid in enumerate(grids(n, q)):
        if case is not None and case != i:
            continue
        total_grids += 1
        cells = [(a,b) for a, mask in enumerate(grid) for b in range(q) if mask & (1 << b)]
        groups, rounds = available_rounds(cells, q)
        print(f'grid {i} {grid}, {len(rounds)} candidate rounds', end=' ', flush=True)
        if count_only:
            print()
            continue
        found = find_disjoint(groups, rounds, r-2)
        if found is None:
            print(f'EXHAUSTED ({monotonic()-start:.2f}s)', flush=True)
            continue
        words = [list(cell) for cell in cells]
        for j in found:
            for table, g in enumerate(rounds[j]):
                for player in groups[g]:
                    words[player].append(table)
        item = schedule_from_words(words, q, 'Enumeration of mutually compatible partitions of a first-two-round grid.')
        save(item)
        print(f'FOUND ({monotonic()-start:.2f}s)', flush=True)
        return True
    if case is not None and not total_grids:
        raise ValueError('grid index outside the enumerated range')
    print(f'{total_grids} grids' + (' counted' if count_only else ' exhausted'))
    return False


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('players', 'tables', 'rounds'):
        parser.add_argument(key, type=int)
    parser.add_argument('--case', type=int)
    parser.add_argument('--count', action='store_true')
    args = parser.parse_args()
    if args.rounds < 3 or not 2 <= args.players // args.tables or args.players > args.tables**2:
        parser.error('requires at least three rounds, group sizes ≥2, and n ≤ tables²')
    classify(args.players, args.tables, args.rounds, args.case, args.count)
