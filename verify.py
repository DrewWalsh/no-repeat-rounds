"""Check individual schedules using only the Python standard library."""

import argparse
import json
from itertools import combinations
from pathlib import Path


def verify(schedule, table_sizes=None):
    players = schedule['players']
    tables = schedule['tables']
    rounds = schedule['rounds']
    if type(players) is not int or type(tables) is not int or not 1 <= tables <= players:
        raise ValueError('invalid player or table count')
    if not isinstance(rounds, list) or not rounds:
        raise ValueError('a schedule must contain at least one round')
    if table_sizes is None:
        small, big_tables = divmod(players, tables)
        sizes = [small] * (tables - big_tables) + [small + 1] * big_tables
    else:
        sizes = sorted(table_sizes)
        if (len(sizes)!=tables or any(type(k) is not int or k<1 for k in sizes)
                or sum(sizes)!=players):
            raise ValueError('the prescribed table sizes must partition the roster')
    roster = list(range(1, players + 1))
    previous = {}
    for number, groups in enumerate(rounds, 1):
        if sorted(map(len, groups)) != sizes:
            raise ValueError(f'round {number} has incorrect table sizes')
        present = [p for group in groups for p in group]
        if any(type(p) is not int for p in present) or sorted(present) != roster:
            raise ValueError(f'round {number} does not contain the full roster exactly once')
        for group in groups:
            for pair in combinations(sorted(group), 2):
                if pair in previous:
                    raise ValueError(f'{pair} meet in both rounds {previous[pair]} and {number}')
                previous[pair] = number
    return len(previous)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='*', type=Path)
    args = parser.parse_args()
    files = args.files or sorted((Path(__file__).parent / 'schedules').glob('*.json'))
    if not files:
        parser.error('no schedules found')
    for path in files:
        schedule = json.loads(path.read_text(encoding='utf-8'))
        pairs = verify(schedule)
        print(f'{path.name}: {len(schedule["rounds"])} rounds, {pairs} distinct pairs')
