"""Exact search for balanced no-repeat schedules, reduced by the first two rounds."""

import argparse
from itertools import combinations
from time import monotonic

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Solver

from construct import save, schedule_from_words
from grids import grids, candidate_groups


def encode(grid, n, q, rounds):
    cells = [(r, c) for r, mask in enumerate(grid) for c in range(q) if mask & (1 << c)]
    small, extra = divmod(n, q)
    groups = list(candidate_groups(cells, small))
    if extra:
        groups.extend(candidate_groups(cells, small+1))
    formula, choices = encode_groups(n, q, rounds-2, groups)
    return formula, cells, groups, choices


def encode_groups(n, q, missing, groups):
    small, extra = divmod(n, q)
    pool, formula = IDPool(), CNF()
    chosen = [pool.id(('group', g)) for g in range(len(groups))]
    choices = [[pool.id((r, g)) for g in range(len(groups))] for r in range(missing)]
    by_player = [[g for g, group in enumerate(groups) if p in group] for p in range(n)]
    by_pair = {}
    for g, group in enumerate(groups):
        for pair in combinations(group, 2):
            by_pair.setdefault(pair, []).append(chosen[g])

    def at_most_one(literals):
        formula.extend(CardEnc.atmost(literals, bound=1, vpool=pool, encoding=EncType.seqcounter))

    for pool_of_groups in by_pair.values():
        at_most_one(pool_of_groups)
    for g, present in enumerate(chosen):
        slots = [row[g] for row in choices]
        at_most_one(slots)
        formula.extend([[-v, present] for v in slots])
    for row in choices:
        for which in by_player:
            lits = [row[g] for g in which]
            formula.append(lits)
            at_most_one(lits)
        if extra:
            # Coverage plus this count also fixes the number of small groups.
            large = [row[g] for g, group in enumerate(groups) if len(group) == small+1]
            formula.extend(CardEnc.equals(large, bound=extra, vpool=pool, encoding=EncType.seqcounter))
    # Sort the new rounds by the group containing player 0. Those groups are distinct.
    for prev, curr in zip(choices, choices[1:]):
        seen_earlier = []
        for g in by_player[0]:
            formula.append([-curr[g], *seen_earlier])
            seen_earlier.append(prev[g])
    return formula, choices


def solve_case(grid, n, q, rounds, engine, budget):
    formula, cells, groups, choices = encode(grid, n, q, rounds)
    with Solver(name=engine, bootstrap_with=formula) as solver:
        if budget:
            solver.conf_budget(budget)
            outcome = solver.solve_limited()
        else:
            outcome = solver.solve()
        if outcome is not True:
            return outcome, solver.accum_stats()['conflicts']
        model = {lit for lit in solver.get_model() if lit > 0}
    words = [list(cell) for cell in cells]
    for row in choices:
        picked = [group for lit, group in zip(row, groups, strict=True) if lit in model]
        for table, group in enumerate(picked):
            for p in group:
                words[p].append(table)
    return schedule_from_words(words, q, 'Exact-cover search over matchings of the first two rounds.'), 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('players', 'tables', 'rounds'):
        parser.add_argument(key, type=int)
    parser.add_argument('--case', type=int)
    parser.add_argument('--conflicts', type=int, default=0, help='per grid; 0 runs to completion')
    parser.add_argument('--solver', default='cadical195')
    parser.add_argument('--grids', action='store_true')
    args = parser.parse_args()
    if args.rounds < 3 or not 2 <= args.players // args.tables or args.players > args.tables**2:
        parser.error('the first-two-round method needs at least three rounds, group size ≥2, and n ≤ tables²')
    started = monotonic()
    outcomes = []
    for i, grid in enumerate(grids(args.players, args.tables)):
        if args.case is not None and i != args.case:
            continue
        if args.grids:
            print(i, *grid)
            continue
        result, conflicts = solve_case(grid, args.players, args.tables, args.rounds, args.solver, args.conflicts)
        if isinstance(result, dict):
            save(result)
            print(f'SAT at grid {i} {grid} in {monotonic()-started:.2f}s', flush=True)
            break
        label = 'UNSAT' if result is False else 'UNKNOWN'
        outcomes.append(label)
        print(f'{i} {grid} {label}; conflicts {conflicts}; {monotonic()-started:.2f}s', flush=True)
    else:
        if not args.grids:
            print(f'tested {len(outcomes)} grids; UNSAT {outcomes.count("UNSAT")}; UNKNOWN {outcomes.count("UNKNOWN")}')
