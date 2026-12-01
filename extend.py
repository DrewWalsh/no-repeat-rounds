"""Add participants without changing the meetings of an existing schedule."""

import argparse
import json
from pathlib import Path

from construct import save
from verify import verify


def extensions(schedule):
    n, q = schedule['players'], schedule['tables']
    groups = schedule['rounds']
    size = n//q
    choices = [[(t, sum(1 << (p-1) for p in group))
                for t, group in enumerate(round_) if len(group) == size] for round_ in groups]

    def assign(number, met, selected):
        if number == len(groups):
            rounds = [[g+[n+1] if i == t else g[:] for i,g in enumerate(round_)]
                      for t,round_ in zip(selected,groups,strict=True)]
            yield dict(players=n+1, tables=q, rounds=rounds,
                       construction='A new participant joins small tables with disjoint rosters in every round.')
            return
        for table, people in choices[number]:
            if not people & met:
                yield from assign(number+1, met | people, selected+(table,))
    yield from assign(0,0,())


def reach(schedule, target):
    if schedule['players'] == target:
        verify(schedule)
        return schedule
    for next_schedule in extensions(schedule):
        answer = reach(next_schedule,target)
        if answer:
            return answer
    return None


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('schedule', type=Path)
    p.add_argument('players', type=int)
    args = p.parse_args()
    initial = json.loads(args.schedule.read_text(encoding='utf-8'))
    verify(initial)
    if args.players <= initial['players']:
        p.error('target roster must be larger')
    result = reach(initial,args.players)
    if result:
        save(result)
        print('Found an extension.')
    else:
        print('Exhausted the extensions of this particular schedule.')
