"""Replace whole blocks in a 24-person four-block packing, then resolve anew."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from time import monotonic

from construct import HERE, save
from verify import verify


def points(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def mask_of(group):
    return sum(1 << p for p in group)


def choose_removals(classes, whole, extra, mixed):
    for complete in combinations(range(len(classes)),whole):
        first = tuple(block for i in complete for block in classes[i])
        rest = [row for i,row in enumerate(classes) if i not in complete]
        bins = [sum(rest,[])] if mixed else rest
        for row in bins:
            for tail in combinations(row,extra):
                yield first+tail


def make_tables(n, kept):
    reserved = {e for block in kept for e in combinations(block,2)}
    free = [e for e in combinations(range(24),2) if e not in reserved]
    free_set = set(free)
    triples = [group for group in combinations(range(24),3)
               if all(e in free_set for e in combinations(group,2))]
    small = list(triples)
    for anchor in range(24,n):
        small.extend(block+(anchor,) for block in free+triples)
    tables = list(kept)+small
    # A retained quadruple is a single exact-cover item. Every other pair of
    # people is a separate item. At 24, six ordinary pairs may remain unused.
    pairs = free+[(p,a) for a in range(24,n) for p in range(24)]
    pair_id = {e:len(kept)+i for i,e in enumerate(pairs)}
    items = [1 << i for i in range(len(kept))]
    items.extend(mask_of(pair_id[e] for e in combinations(block,2)) for block in small)
    required = {24:len(kept),25:len(kept)+len(free),26:len(kept)+len(pairs)}[n]
    return tables,items,len(kept)+len(pairs),required


def possible_rounds(n, tables):
    masks = [mask_of(block) for block in tables]
    contains = [tuple(i for i,block in enumerate(tables) if p in block) for p in range(n)]
    big = tuple(len(block)==4 for block in tables)

    def cover(left, need_big, need_small, picked):
        if not left:
            yield picked
            return
        p = (left & -left).bit_length()-1
        for i in contains[p]:
            large = big[i]
            if (large and not need_big) or (not large and not need_small):
                continue
            if masks[i] & left == masks[i]:
                yield from cover(left^masks[i],need_big-large,need_small-(not large),picked+(i,))
    return cover((1 << n)-1,n-21,28-n,())


def resolve(n,kept):
    tables, items, total, required = make_tables(n,kept)
    rounds = list(possible_rounds(n,tables))
    if len(rounds)<9:
        return None,len(rounds),0
    used = [sum(items[i] for i in rd) for rd in rounds]
    by_item = [0]*total
    for i,seen in enumerate(used):
        for e in points(seen):
            by_item[e] |= 1 << i
    if any(not hits for hits in by_item[:required]):
        return None,len(rounds),0
    blocks = []
    for seen in used:
        overlap = 0
        for e in points(seen):
            overlap |= by_item[e]
        blocks.append(overlap)
    nodes = 0

    def search(remaining,available,depth):
        nonlocal nodes
        nodes += 1
        if not remaining:
            return () if depth==9 else None
        if depth==9 or available.bit_count()<9-depth:
            return None
        candidates = min((available & by_item[e] for e in points(remaining)),key=int.bit_count)
        for i in points(candidates):
            tail = search(remaining & ~used[i],available & ~blocks[i],depth+1)
            if tail is not None:
                return (i,)+tail
        return None

    arrangement = search((1 << required)-1,(1 << len(rounds))-1,0)
    if arrangement is None:
        return None,len(rounds),nodes
    answer = dict(players=n,tables=7,rounds=[[[p+1 for p in tables[i]] for i in rounds[j]]
                  for j in arrangement],construction='Repartitioning a resolvable 24-person packing of quadruples.')
    verify(answer)
    return answer,len(rounds),nodes


def run(args):
    base = json.loads(args.seed.read_text(encoding='utf-8'))
    verify(base)
    classes = [[tuple(sorted(p-1 for p in group)) for group in rd] for rd in base['rounds']]
    if base['players']!=24 or len(classes)!=7 or any(len(block)!=4 for rd in classes for block in rd):
        raise ValueError('start with seven rounds of six quadruples on 24 people')
    all_quads = set(sum(classes,[]))
    whole = 2 if args.players==24 else 1
    counts = Counter()
    start = monotonic()
    for i,removed in enumerate(choose_removals(classes,whole,3,args.mixed)):
        if i%args.shards != args.shard:
            continue
        if args.limit and counts['examined']>=args.limit:
            break
        counts['examined'] += 1
        degrees = Counter(p for block in removed for p in block)
        if args.players==26 and max(degrees.values())>2:
            continue
        found,options,nodes = resolve(args.players,sorted(all_quads-set(removed)))
        counts['admissible'] += 1
        counts['rounds'] += options
        counts['nodes'] += nodes
        if found:
            save(found)
            print('Verified solution',i,dict(counts),flush=True)
            return
        if counts['admissible']%25==0:
            print(dict(counts),f'{monotonic()-start:.2f}s',flush=True)
    print('Finished',dict(counts),f'{monotonic()-start:.2f}s')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('players',type=int,choices=(24,26))
    parser.add_argument('--seed',type=Path,default=HERE/'schedules/24-6.json')
    parser.add_argument('--mixed',action='store_true',help='take the three extra deleted blocks from any class')
    parser.add_argument('--limit',type=int,default=0)
    parser.add_argument('--shards',type=int,default=1)
    parser.add_argument('--shard',type=int,default=0)
    run(parser.parse_args())
