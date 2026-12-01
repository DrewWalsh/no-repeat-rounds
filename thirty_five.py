"""Test 35 people, seven tables and eight rounds under a seven-cycle of rounds."""

import argparse
from functools import lru_cache
from itertools import combinations, permutations
import json
from math import comb
from time import monotonic

from construct import HERE, develop, save


TYPES = ((2, 2, 1, 1, 1, 0, 0), (2, 2, 2, 1, 0, 0, 0), (3, 1, 1, 1, 1, 0, 0))
ROWS = [tuple(sorted(set(permutations(kind)))) for kind in TYPES]
TYPENO = {row: k for k, rows in enumerate(ROWS) for row in rows}


def fit(a, b):
    shared = sum(x*y for x, y in zip(a, b))
    # Every participant misses just two partners. Type zero spends both
    # missing partners within its own orbit. No cross difference may repeat.
    return (6 if min(TYPENO[a], TYPENO[b]) == 0 else 4) <= shared <= 6


def profile_key(rows):
    columns = list(zip(*rows))
    return min(tuple(sorted(tuple(col[i] for i in order) for col in columns))
               for order in permutations(range(5)))


def profiles():
    seen = set()

    def fill(rows, totals, minimum):
        if len(rows) == 4:
            last = tuple(5-x for x in totals)
            if TYPENO.get(last, -1) < minimum or not all(fit(a, last) for a in rows):
                return
            complete = rows + (last,)
            key = profile_key(complete)
            if key not in seen:
                seen.add(key)
                yield complete
            return
        equal = [i for i in range(1, 7) if all(row[i] == row[i-1] for row in rows)]
        for k in range(minimum, 3):
            for row in ROWS[k]:
                if any(row[i-1] > row[i] for i in equal):
                    continue
                next_totals = tuple(x+y for x, y in zip(totals, row))
                if max(next_totals) > 5 or not all(fit(a, row) for a in rows):
                    continue
                yield from fill(rows + (row,), next_totals, k)
    yield from fill((), (0,)*7, 0)


def rotate(mask, step):
    return ((mask << step) | (mask >> (7-step))) & 127


@lru_cache(maxsize=None)
def patterns(shape):
    # One representative of each translation. Relative origins will be chosen
    # after checking meetings among the seven rotating rounds.
    result = set()
    for order in permutations(range(7)):
        first = 0
        diffs = set()
        masks = []
        for size in shape:
            block = order[first:first+size]
            if tuple(sorted(block)) != block:
                break
            before = len(diffs)
            diffs.update(min((b-a) % 7, (a-b) % 7) for a, b in combinations(block, 2))
            if len(diffs) - before != comb(size, 2):
                break
            masks.append(sum(1 << x for x in block))
            first += size
        else:
            result.add(min(tuple(rotate(m, k) for m in masks) for k in range(7)))
    return tuple(sorted(result))


@lru_cache(maxsize=None)
def block_differences(a, b):
    result = 0
    for i in range(7):
        if a & (1 << i):
            shifted = rotate(b, (-i) % 7)
            if shifted & result:
                return -1
            result |= shifted
    return result


def offsets(a, b):
    used = 0
    for x, y in zip(a, b):
        d = block_differences(x, y)
        if d < 0 or d & used:
            return 0
        used |= d
    return sum(1 << k for k in range(7) if not (used & (1 << ((-k) % 7))))


@lru_cache(maxsize=4096)
def relation(left, right):
    return tuple({j: mask for j, b in enumerate(patterns(right)) if (mask := offsets(a, b))}
                 for a in patterns(left))


def solve(rows):
    # Constrain the sparsest pair first, then the next least-compatible family.
    relations = {}
    density = {}
    for i, j in combinations(range(5), 2):
        graph = relation(rows[i], rows[j])
        count = sum(len(neighbours) for neighbours in graph)
        if not count:
            return None
        density[i, j] = count / (len(graph)*len(patterns(rows[j])))
        relations[i, j] = graph
    order = list(min(density, key=density.get))
    while len(order) < 5:
        order.append(min((i for i in range(5) if i not in order),
                         key=lambda i: sum(density[tuple(sorted((i, j)))] for j in order)))
    choices = {}

    def place(at):
        if at == 5:
            return tuple(tuple(rotate(m, choices[i][1]) for m in patterns(rows[i])[choices[i][0]])
                         for i in range(5))
        i = order[at]
        for p in range(len(patterns(rows[i]))):
            allowed = 127 if at else 1
            for j, (other, origin) in choices.items():
                if j < i:
                    delta = relations[j, i][other].get(p, 0)
                else:
                    mask = relations[i, j][p].get(other, 0)
                    delta = sum(1 << ((-k) % 7) for k in range(7) if mask & (1 << k))
                allowed &= rotate(delta, origin)
                if not allowed:
                    break
            for k in range(7):
                if allowed & (1 << k):
                    choices[i] = p, k
                    solution = place(at+1)
                    del choices[i]
                    if solution:
                        return solution
        return None
    return place(0)


def certificate(solution):
    fixed = [[1+7*i+j for i in range(5)] for j in range(7)]
    starter = [[1+7*i+j for i in range(5) for j in range(7) if solution[i][t] & (1 << j)]
               for t in range(7)]
    return dict(players=35, tables=7, rounds=8, cycles=[7]*5, period=7,
                fixedRounds=[fixed], starters=[starter])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profiles', action='store_true')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int)
    args = p.parse_args()
    started = monotonic()
    count = 0
    for i, shape in enumerate(profiles()):
        count = i + 1
        if args.stop is not None and i >= args.stop:
            break
        if i < args.start or args.profiles:
            continue
        solution = solve(shape)
        if solution:
            entry = certificate(solution)
            item = develop(entry)
            (HERE/'starters/35-7-8.json').write_text(json.dumps(entry, indent=2)+'\n',encoding='utf-8')
            save(item)
            print(f'Found an eight-round schedule at profile {i}.')
            break
        if i % 50 == 49:
            print(f'Checked {i+1} profiles in {monotonic()-started:.1f}s.', flush=True)
    else:
        print(f'{count} profiles; {monotonic()-started:.2f}s.', flush=True)
