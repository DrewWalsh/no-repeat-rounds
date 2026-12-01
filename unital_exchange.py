"""Replace four participants in a resolvable 28-point design by one or two."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from time import monotonic

from construct import save, schedule_from_words
from verify import verify


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def tables(words):
    groups = [0]*63
    for p,word in enumerate(words):
        for r,t in enumerate(word):
            groups[7*r+t] |= 1 << p
    return groups


def single(options, doubles):
    if len({i//7 for i in doubles}) < len(doubles):
        return None
    covered = chosen = 0
    for i in doubles:
        fixed = options[i]
        if fixed & covered:
            return None
        covered |= fixed
        chosen |= 1 << i
    remaining = [r for r in range(9) if not any(i//7 == r for i in doubles)]
    def finish(j, used, selection):
        if j == len(remaining):
            return (selection,)
        for i in range(7*remaining[j],7*remaining[j]+7):
            if i in options and not used & options[i]:
                result = finish(j+1,used | options[i],selection | (1 << i))
                if result:
                    return result
        return None
    return finish(0,covered,chosen)


def pair(options, removed):
    # Each new person must meet every one of the 24 fixed people once and
    # use one table in each round. Enumerate these exact covers.
    full = ((1 << 28)-1) ^ removed
    required = full | (((1 << 9)-1) << 28)
    cells = [0]*37
    hits = {}
    for i,people in options.items():
        hits[i] = people | (1 << (28+i//7))
        for j in bits(hits[i]):
            cells[j] |= 1 << i
    blocked = {}
    for i,columns in hits.items():
        exclusions = 0
        for j in bits(columns):
            exclusions |= cells[j]
        blocked[i] = exclusions
    found = []
    def find(pending, available, track):
        if not pending:
            for previous in found:
                if not previous & track:
                    return previous,track
            found.append(track)
            return None
        options_here = min((cells[j] & available for j in bits(pending)),key=int.bit_count)
        for i in bits(options_here):
            result = find(pending ^ hits[i],available & ~blocked[i],track | (1 << i))
            if result:
                return result
        return None
    result = find(required,sum(1 << i for i in options),0)
    return result,len(found)


def seating(groups, removed, tracks, source, design):
    names = {p:i for i,p in enumerate(bits(((1 << 28)-1)^removed),1)}
    rounds = [[[] for _ in range(7)] for _ in range(9)]
    for i,group in enumerate(groups):
        rounds[i//7][i%7] = [names[p] for p in bits(group & ~removed)]
    for p,track in enumerate(tracks,25):
        for i in bits(track):
            rounds[i//7][i%7].append(p)
    item = dict(players=24+len(tracks),tables=7,rounds=rounds,source=source,
                construction=f'Four participants of resolution {design} on 28 points replaced by {len(tracks)}.')
    verify(item)
    return item


def investigate(data, target, maximum, keep_going):
    words = [tuple(map(int,w)) for w in data['words']]
    schedule_from_words(words,7,'Input resolution.')
    groups = tables(words)
    stats = Counter()
    started = monotonic()
    for four in combinations(range(28),4):
        stats['four-sets'] += 1
        if maximum and stats['four-sets'] > maximum:
            break
        removed = sum(1 << p for p in four)
        options,doubles = {},[]
        for i,group in enumerate(groups):
            count = (group & removed).bit_count()
            if count > 2:
                break
            if count:
                options[i] = group & ~removed
                if count == 2:
                    doubles.append(i)
        else:
            stats['caps'] += 1
            assert len(doubles) == 6
            tracks = single(options,doubles) if target == 25 else None
            if target == 26:
                tracks,count = pair(options,removed)
                stats['largest track pool'] = max(stats['largest track pool'],count)
            if tracks:
                stats['solutions'] += 1
                save(seating(groups,removed,tracks,
                            'https://doi.org/10.2478/s12175-009-0113-8',data['id']))
                print(data['id'],target,'SOLUTION',four,flush=True)
                if not keep_going:
                    break
    print(data['id'],target,dict(stats),f'{monotonic()-started:.2f}s',flush=True)
    return stats['solutions']


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path,help='JSON resolutions with id and 28 nine-symbol words apiece')
    p.add_argument('target',type=int,choices=(25,26))
    p.add_argument('--design')
    p.add_argument('--limit',type=int)
    p.add_argument('--all',action='store_true',help='count all solutions in each input resolution')
    args = p.parse_args()
    for entry in json.loads(args.data.read_text(encoding='utf-8'))['resolutions']:
        if not args.design or entry['id'] == args.design:
            if investigate(entry,args.target,args.limit,args.all) and not args.all:
                break
