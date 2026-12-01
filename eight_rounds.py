"""Search eight cyclic rounds for 29 people at seven tables via three eight-cycles."""

import argparse
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb
from time import monotonic

from construct import HERE, develop, save
from group_actions import algebra, cosets, subgroups_of_index


SHORT_TYPES=((1,4),(1,2,2),(1,1,1,2),(1,1,1,1,1))
CAPACITIES=(3,3,3,3,3,5,4)


def orbit_blocks(short):
    start=0
    for c in short:
        yield tuple(range(start,start+c))
        start+=c


def profiles(short):
    allocations=[]
    for c in short:
        allocations.append([a for a in product(range(min(3,c)+1),repeat=c) if sum(a)==c])
    shapes=set()
    for parts in product(*allocations):
        first=tuple(x for block in parts for x in block)
        for big in range(4):
            shape=first+(big,3-big)
            if sum(comb(x,2) for x in shape)<=3:
                shapes.add(shape)
    for a,b in combinations_with_replacement(sorted(shapes),2):
        c=tuple(n-x-y for n,x,y in zip(CAPACITIES,a,b))
        if c < b or c not in shapes:
            continue
        if all(sum(x*y for x,y in zip(u,v))<=8 for u,v in ((a,b),(a,c),(b,c))):
            yield a,b,c


@lru_cache(maxsize=None)
def internal(name,mask):
    table,inv=algebra(name)
    used=0
    residues=[i for i in range(8) if mask&(1<<i)]
    for a,b in combinations(residues,2):
        d=table[inv[a]][b]
        bit=1<<min(d,inv[d])
        if d==inv[d] or bit&used:
            return -1
        used|=bit
    return used


@lru_cache(maxsize=None)
def patterns(shape,name,subgroups):
    short=tuple(8//len(h) for h in subgroups)
    ends={blocks[-1]:blocks for blocks in orbit_blocks(short)}
    table,inv=algebra(name)
    classes={}
    for blocks,h in zip(orbit_blocks(short),subgroups):
        reps,cls=cosets(name,h)
        for j,block in enumerate(blocks):
            classes[block]=[cls[table[inv[i]][reps[j]]] for i in range(8)]
    subsets=[[x for x in range(256) if x.bit_count()==count and internal(name,x)>=0] for count in shape]
    def assign(block, left, differences, parts):
        if block==len(shape):
            yield parts
            return
        for m in subsets[block]:
            if (m & left)!=m or (internal(name,m) & differences):
                continue
            extended=parts+(m,)
            if block in ends:
                group=ends[block]
                residues={classes[t][i] for t in group
                          for i in range(8) if extended[t] & (1<<i)}
                if len(residues)!=len(group):
                    continue
            yield from assign(block+1,left^m,differences|internal(name,m),extended)
    # The fixed short participant meets one member of each eight-cycle in the
    # first table. Independent translations put all three members at label zero.
    return tuple(assign(1,254,0,(1,)))


@lru_cache(maxsize=None)
def cross(name,a,b):
    table,inv=algebra(name)
    seen=0
    for i in range(8):
        if a & (1<<i):
            differences=sum(1<<table[inv[i]][j] for j in range(8) if b & (1<<j))
            if seen & differences:
                return 256
            seen |= differences
    return seen


def compatible(name,a,b):
    used=0
    for x,y in zip(a,b):
        new=cross(name,x,y)
        if new==256 or (used & new):
            return False
        used|=new
    return True


def edges(name,left,right):
    return [sum(1<<j for j,b in enumerate(right) if compatible(name,a,b)) for a in left]


def find_triangle(name,pats):
    a,b,c=pats
    ab,ac,bc=edges(name,a,b),edges(name,a,c),edges(name,b,c)
    for i,bs in enumerate(ab):
        if not ac[i]:
            continue
        while bs:
            bit=bs & -bs
            j=bit.bit_length()-1
            bs^=bit
            third=ac[i] & bc[j]
            if third:
                k=(third & -third).bit_length()-1
                return a[i],b[j],c[k]
    return None


def certificate(name,subgroups,solution):
    groups=[[25+i] if i<5 else [] for i in range(7)]
    for family,pattern in enumerate(solution):
        for t,m in enumerate(pattern):
            groups[t].extend(8*family+j+1 for j in range(8) if m & (1<<j))
    return dict(players=29,tables=7,rounds=8,group=name,regularOrbits=3,
                shortSubgroups=subgroups,starter=groups,method='Exact enumeration of relative differences')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--type',type=int,choices=range(len(SHORT_TYPES)))
    parser.add_argument('--profiles',action='store_true')
    parser.add_argument('--group',choices=('C8','Q8'),default='C8')
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--stop',type=int)
    args=parser.parse_args()
    for k,short in enumerate(SHORT_TYPES):
        if args.type is not None and args.type!=k:
            continue
        shapes=list(profiles(short))
        print(f'{short}: {len(shapes)} occupancy profiles',flush=True)
        if args.profiles:
            continue
        start=monotonic()
        for hs in product(*(subgroups_of_index(args.group,c) for c in short)):
            for i,shape in enumerate(shapes):
                if i<args.start or (args.stop is not None and i>=args.stop):
                    continue
                packs=[patterns(row,args.group,hs) for row in shape]
                found=find_triangle(args.group,packs) if all(packs) else None
                if found:
                    entry=certificate(args.group,hs,found)
                    item=develop(entry)
                    path=HERE/'starters/29-7-8.json'
                    if not path.exists():
                        path.write_text(json.dumps(entry,indent=2)+'\n',encoding='utf-8')
                    save(item)
                    print(f'witness at profile {i} in {monotonic()-start:.2f}s',flush=True)
                    raise SystemExit
        print(f'requested profiles exhausted in {monotonic()-start:.2f}s',flush=True)
