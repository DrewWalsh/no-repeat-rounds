"""Multiplication, inverses and left cosets for groups of order eight."""

from functools import lru_cache
from itertools import combinations, product


@lru_cache(maxsize=None)
def algebra(name):
    def mul(a,b):
        if name=='C8':
            return (a+b)%8
        if name!='Q8':
            raise ValueError('expected C8 or Q8')
        # 1,i,j,k and their negatives. i*j = k, j*k = i, k*i = j.
        x,y=a&3,b&3
        sign=(a^b)&4
        if x and y and (x==y or (x,y) not in ((1,2),(2,3),(3,1))):
            sign^=4
        return (x^y)|sign
    table=tuple(tuple(mul(a,b) for b in range(8)) for a in range(8))
    inv=tuple(row.index(0) for row in table)
    return table,inv


@lru_cache(maxsize=None)
def subgroups_of_index(name,index):
    table,_=algebra(name)
    ans=[]
    for rest in combinations(range(1,8),8//index-1):
        h=(0,)+rest
        if all(table[x][y] in h for x,y in product(h,repeat=2)):
            ans.append(h)
    return tuple(ans)


@lru_cache(maxsize=None)
def cosets(name,subgroup):
    table,_=algebra(name)
    classes=sorted({tuple(sorted(table[g][h] for h in subgroup)) for g in range(8)})
    return tuple(c[0] for c in classes),tuple(next(i for i,c in enumerate(classes) if x in c) for x in range(8))


def group_rounds(cert):
    group=cert['group']
    table,_=algebra(group)
    orbits=[(0,)]*cert['regularOrbits']+[tuple(h) for h in cert['shortSubgroups']]
    rounds=[]
    for multiplier in range(8):
        mapping=[0]
        for h in orbits:
            reps,cls=cosets(group,h)
            start=len(mapping)
            mapping.extend(start+cls[table[multiplier][r]] for r in reps)
        rounds.append([sorted(mapping[p] for p in t) for t in cert['starter']])
    return rounds
