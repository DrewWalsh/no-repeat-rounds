"""Change the roster while preserving every meeting between the people who stay."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
from time import monotonic

from construct import save, schedule_from_words
from mobile_tracks import bits
from verify import verify


def prepare(item):
    verify(item)
    groups = [sum(1 << (p-1) for p in table) for rd in item['rounds'] for table in rd]
    absent = [sum(1 << j for j in pair) for pair in combinations(range(item['players']),2)
              if not any(all(g & (1 << j) for j in pair) for g in groups)]
    return groups,absent


def itineraries(groups, fixed, r, q, n, incoming, budget, limit):
    k,extra = divmod(n,q)
    maximum = k + bool(extra)
    offset = fixed.bit_length()
    lower,upper = [],[]
    cells = [0]*(offset+r)
    hits = {}
    for slot,group in enumerate(groups):
        partners = group & fixed
        count = partners.bit_count()
        lower.append(max(0,k-count))
        upper.append(min(incoming,maximum-count))
        if upper[-1] < lower[-1]:
            return [],[],[],False
        if upper[-1]:
            hits[slot] = partners | (1 << (offset+slot//q))
            for c in bits(hits[slot]):
                cells[c] |= 1 << slot
    for start in range(0,len(groups),q):
        if sum(lower[start:start+q]) > incoming or sum(upper[start:start+q]) < incoming:
            return [],[],[],False
    blocked = {}
    for slot,requirements in hits.items():
        conflicts = 0
        for c in bits(requirements):
            conflicts |= cells[c]
        blocked[slot] = conflicts
    rounds = ((1 << r)-1) << offset
    tracks = []
    limited = False
    def visit(pending,available,track,skipped):
        nonlocal limited
        if not pending & rounds:
            missed = skipped + pending.bit_count()
            if missed <= budget:
                tracks.append((track,missed))
                limited = len(tracks) >= limit
            return
        # The extra option on a person column is to leave that pair absent.
        choice = min(bits(pending),key=lambda c:(cells[c] & available).bit_count()
                     + int(c < offset and skipped < budget))
        choices = cells[choice] & available
        for slot in bits(choices):
            visit(pending ^ hits[slot],available & ~blocked[slot],track | (1 << slot),skipped)
            if limited:
                return
        if choice < offset and skipped < budget:
            visit(pending ^ (1 << choice),available & ~choices,track,skipped+1)
    visit(fixed | rounds,sum(1 << slot for slot in hits),0,0)
    return tracks,lower,upper,limited


def assemble(tracks,lower,upper,incoming,budget,node_limit):
    cover = [0]*len(lower)
    occurrences = [tuple(bits(track)) for track,_ in tracks]
    exact = 0
    for i,slots in enumerate(occurrences):
        if not tracks[i][1]:
            exact |= 1 << i
        for slot in slots:
            cover[slot] |= 1 << i
    conflicts,meets = [],[]
    for i,slots in enumerate(occurrences):
        once = twice = 0
        for slot in slots:
            twice |= once & cover[slot]
            once |= cover[slot]
        conflicts.append(twice | (1 << i))
        meets.append(once)
    nodes = 0
    def pick(need,possible,chosen,left,allow):
        nonlocal nodes
        if not left:
            return () if not need and not allow else None
        if nodes >= node_limit:
            return None
        nodes += 1
        if not allow:
            possible &= exact
            for j in bits(chosen):
                possible &= meets[j]
        if possible.bit_count() < left:
            return None
        opts = possible
        best = len(tracks)+1
        for slot in bits(need):
            candidates = possible & cover[slot]
            slack = candidates.bit_count()-lower[slot]
            if slack < 0 or lower[slot] > left:
                return None
            if slack < best:
                best,opts = slack,candidates
        for i in bits(opts):
            possible &= ~(1 << i)
            cost = tracks[i][1] + (chosen & ~meets[i]).bit_count()
            if cost > allow:
                continue
            rest = possible & ~conflicts[i]
            pending = need
            for slot in occurrences[i]:
                lower[slot] -= 1
                if lower[slot] == 0:
                    pending &= ~(1 << slot)
                upper[slot] -= 1
                if upper[slot] == 0:
                    rest &= ~cover[slot]
            ans = pick(pending,rest,chosen | (1 << i),left-1,allow-cost)
            for slot in occurrences[i]:
                lower[slot] += 1
                upper[slot] += 1
            if ans is not None:
                return (i,) + ans
            if nodes >= node_limit:
                break
        return None
    required = sum(1 << i for i,n in enumerate(lower) if n > 0)
    chosen = pick(required,(1 << len(tracks))-1,0,incoming,budget)
    return chosen,nodes


def search(item,target,removed_count,subsets,limits,label):
    groups,absent = prepare(item)
    n,q,r = item['players'],item['tables'],len(item['rounds'])
    k,big = divmod(target,q)
    leave = comb(target,2)-r*((q-big)*comb(k,2)+big*comb(k+1,2))
    incoming = target-(n-removed_count)
    if leave < 0 or not 1 <= incoming <= target:
        raise ValueError('incompatible roster or replacement size')
    stats = Counter()
    started = monotonic()
    for old in subsets:
        stats['sets'] += 1
        removed = sum(1 << p for p in old)
        budget = leave - sum(not (pair & removed) for pair in absent)
        if budget < 0:
            continue
        fixed = ((1 << n)-1)^removed
        tracks,low,high,limited = itineraries(groups,fixed,r,q,target,incoming,budget,limits[0])
        stats['track limits'] += limited
        if len(tracks) < incoming:
            continue
        found,nodes = assemble(tracks,low,high,incoming,budget,limits[1])
        stats['nodes'] += nodes
        stats['node limits'] += nodes >= limits[1]
        if found:
            names = {p:i for i,p in enumerate(bits(fixed),1)}
            rounds = [[[names[p] for p in bits(groups[r0*q+t] & fixed)] for t in range(q)] for r0 in range(r)]
            for p,i in enumerate(found,len(names)+1):
                for slot in bits(tracks[i][0]):
                    rounds[slot//q][slot%q].append(p)
            result = dict(players=target,tables=q,rounds=rounds,
                          construction=f'An itinerary exchange from {label} with {removed_count} departures and {incoming} arrivals.')
            if 'source' in item:
                result['source'] = item['source']
            verify(result)
            save(result)
            print('SOLUTION',target,label,old,flush=True)
            break
        if stats['sets'] % 2000 == 0:
            print('progress',target,label,dict(stats),f'{monotonic()-started:.1f}s',flush=True)
    print(target,label,dict(stats),f'{monotonic()-started:.1f}s',flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('target',type=int)
    p.add_argument('remove',type=int)
    p.add_argument('--design')
    p.add_argument('--samples',type=int,default=0)
    p.add_argument('--seed',type=int,default=4)
    p.add_argument('--tracks',type=int,default=12000)
    p.add_argument('--nodes',type=int,default=90000)
    args = p.parse_args()
    data = json.loads(args.input.read_text(encoding='utf-8'))
    if args.design:
        design = next(d for d in data['resolutions'] if d['id'] == args.design)
        data = schedule_from_words([tuple(map(int,w)) for w in design['words']],7,args.design,data['doi'])
    label = args.design or args.input.stem
    roster = range(data['players'])
    if args.samples:
        rng = random.Random(args.seed)
        samples = (rng.sample(roster,args.remove) for _ in range(args.samples))
    else:
        samples = combinations(roster,args.remove)
    search(data,args.target,args.remove,samples,(args.tracks,args.nodes),label)
