"""Reassign selected participants across all rounds while preserving the other seats."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
from time import monotonic

from construct import save
from verify import verify


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def describe(item):
    contacts, visits = Counter(), Counter()
    for groups in item['rounds']:
        for table in groups:
            contacts.update(combinations(sorted(table), 2))
            for p in table:
                visits[p] += len(table)-1
    n = item['players']
    leave = comb(n, 2) - sum(contacts.values())
    repeated = [pair for pair, count in contacts.items() if count > 1]
    mandatory = {p for p, count in visits.items() if count > n-1 or n-1-count > leave}
    return repeated, mandatory


def tracks(item, mobile, limit):
    n, rounds = item['players'], item['rounds']
    outside = set(range(1, n+1)) - mobile
    fixed_seats, fixed_pairs = [], set()
    slots, capacities, fixed_visits = [], [], Counter()
    for r, groups in enumerate(rounds):
        fixed_seats.append([])
        for g, table in enumerate(groups):
            fixed = sorted(outside.intersection(table))
            pairs = set(combinations(fixed, 2))
            if not pairs.isdisjoint(fixed_pairs):
                return [],[],[],[],False
            fixed_pairs.update(pairs)
            fixed_seats[r].append(fixed)
            vacancies = len(table) - len(fixed)
            if vacancies:
                slots.append((r, g, fixed))
                capacities.append(vacancies)
                for p in fixed:
                    fixed_visits[p] += vacancies
    if any(count > len(mobile) for count in fixed_visits.values()):
        return fixed_seats,slots,capacities,[],False
    # A fixed person with s vacancies across their tables must meet all s
    # mobile people. Each possible track must therefore cover that person.
    required = (1 << len(rounds)) - 1
    for p in outside:
        if fixed_visits[p] == len(mobile):
            required |= 1 << (len(rounds)+p)
    covers = [0]*(len(rounds)+n+1)
    constraints = []
    for i,(r,_,fixed) in enumerate(slots):
        cells = [r] + [len(rounds)+p for p in fixed]
        constraints.append(cells)
        for cell in cells:
            covers[cell] |= 1 << i
    blocked, hits = [], []
    for cells in constraints:
        blocked_mask = 0
        for cell in cells:
            blocked_mask |= covers[cell]
        blocked.append(blocked_mask)
        hits.append(required & sum(1 << cell for cell in cells))
    candidates = []
    def find(pending, available, track):
        if not pending:
            candidates.append(track)
            return
        choices = min((covers[c] & available for c in bits(pending)),key=int.bit_count)
        for i in bits(choices):
            if len(candidates) >= limit:
                break
            find(pending ^ hits[i],available & ~blocked[i],track | (1 << i))
    find(required,(1 << len(slots))-1,0)
    return fixed_seats,slots,capacities,candidates,len(candidates) >= limit


def assemble(capacities, candidates, node_limit):
    cover = [0]*len(capacities)
    occupants = [list(bits(track)) for track in candidates]
    for i,track in enumerate(occupants):
        for cell in track:
            cover[cell] |= 1 << i
    conflicts = []
    for i,track in enumerate(occupants):
        blocked = 1 << i
        for a,b in combinations(track, 2):
            blocked |= cover[a] & cover[b]
        conflicts.append(blocked)
    nodes = 0
    def pick(needed, available):
        nonlocal nodes
        if not needed:
            return ()
        if nodes >= node_limit:
            return None
        nodes += 1
        smallest, options = len(candidates)+1, 0
        for cell in bits(needed):
            choices = available & cover[cell]
            slack = choices.bit_count() - capacities[cell]
            if slack < 0:
                return None
            if slack < smallest:
                smallest,options = slack,choices
        for i in bits(options):
            available &= ~(1 << i)
            pending = needed
            remaining = available & ~conflicts[i]
            for cell in occupants[i]:
                capacities[cell] -= 1
                if not capacities[cell]:
                    pending &= ~(1 << cell)
                    remaining &= ~cover[cell]
            result = pick(pending,remaining)
            for cell in occupants[i]:
                capacities[cell] += 1
            if result is not None:
                return (i,) + result
            if nodes >= node_limit:
                break
        return None
    answer = pick((1 << len(capacities))-1,(1 << len(candidates))-1)
    return answer,nodes


def repair(item, mobile, track_limit, node_limit):
    fixed,slots,capacities,candidates,limited = tracks(item,mobile,track_limit)
    if len(candidates) < len(mobile):
        return None,len(candidates),0,limited
    chosen,nodes = assemble(capacities,candidates,node_limit)
    if chosen is None:
        return None,len(candidates),nodes,limited or nodes >= node_limit
    for p,i in zip(sorted(mobile),chosen,strict=True):
        for cell in bits(candidates[i]):
            r,g,_ = slots[cell]
            fixed[r][g].append(p)
    result = dict(players=item['players'],tables=item['tables'],rounds=fixed,
                  construction='A seating completed by reassigning whole itineraries.')
    verify(result)
    return result,len(candidates),nodes,limited


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed',type=Path)
    parser.add_argument('--mobile',nargs=2,type=int,default=(4,10),metavar=('LOW','HIGH'))
    parser.add_argument('--trials',type=int,default=500)
    parser.add_argument('--random',type=int,default=26)
    parser.add_argument('--tracks',type=int,default=12000)
    parser.add_argument('--nodes',type=int,default=80000)
    args = parser.parse_args()
    item = json.loads(args.seed.read_text(encoding='utf-8'))
    if not isinstance(item['rounds'],list):
        parser.error('expected a schedule containing the actual rounds')
    n = item['players']
    if not 1 <= args.mobile[0] <= args.mobile[1] <= n:
        parser.error('mobile range must be within the roster')
    repeats,mandatory = describe(item)
    rng = random.Random(args.random)
    tried, total, limited_count, max_tracks, nodes = set(),0,0,0,0
    started = monotonic()
    for trial in range(args.trials):
        mobile = mandatory.copy()
        rng.shuffle(repeats)
        for edge in repeats:
            if mobile.isdisjoint(edge):
                mobile.add(rng.choice(edge))
        size = rng.randint(*args.mobile)
        pool = sorted(set(range(1,n+1))-mobile)
        mobile.update(rng.sample(pool,max(0,size-len(mobile))))
        key = frozenset(mobile)
        if key in tried:
            continue
        tried.add(key)
        solution,count,visited,limited = repair(item,mobile,args.tracks,args.nodes)
        total += 1
        limited_count += limited
        max_tracks = max(max_tracks,count)
        nodes += visited
        if solution:
            print(f'Valid completion with {len(mobile)} mobile people at trial {trial+1}.',flush=True)
            save(solution)
            break
        if total % 250 == 0:
            print(f'{total} distinct mobile sets, {limited_count} budget limits, largest pool {max_tracks}, '
                  f'{nodes:,} assembly nodes in {monotonic()-started:.1f}s.',flush=True)
    print(f'{total} distinct sets examined; {limited_count} reached a budget. Elapsed {monotonic()-started:.1f}s.')
