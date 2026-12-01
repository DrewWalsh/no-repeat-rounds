"""Classify the 42-point Kakeya sets of AG(2,8) as point sets and as presentations."""
import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations,product
import json
from pathlib import Path

from affine_eight import FULL, LINES, MULT, envelopes, normal_forms


def frobenius(intercepts):
    squared=lambda v:MULT[v][v]
    image=[squared(intercepts[0])]+[0]*8
    for m,b in enumerate(intercepts[1:]):
        image[1+squared(m)]=squared(b)
    return tuple(image)


@lru_cache(None)
def line_key(intercepts,semilinear):
    keys=[]
    for _ in range(3 if semilinear else 1):
        keys.append(min(normal_forms(intercepts)))
        intercepts=frobenius(intercepts)
    return min(keys)


def defining_tuples(points):
    full=[[i for i,line in enumerate(row) if not line & ~points] for row in LINES]
    for intercepts in product(*full):
        if union(intercepts)==points:
            yield intercepts


def union(intercepts):
    points=0
    for direction,intercept in enumerate(intercepts):
        points|=LINES[direction][intercept]
    return points


def spectrum(intercepts):
    active=[row[b] for row,b in zip(LINES,intercepts)]
    return Counter(sum(line>>p&1 for line in active) for p in range(64))


def km_completions(intercepts):
    selected=[row[b] for row,b in zip(LINES,intercepts)]
    parity=0
    for line in selected:parity^=line
    answers=[]
    for d,row in enumerate(LINES):
        for a,b in combinations([i for i in range(8) if i!=intercepts[d]],2):
            if row[a]^row[b]!=parity:continue
            all_lines=selected+[row[a],row[b]]
            if all(sum(line>>p&1 for line in all_lines) in (0,2,4) for p in range(64)):
                answers.append((d,a,b))
    return answers


def switch_count(intercepts,k):
    # Restore exactly k parallel translates and test for a minimum Kakeya set.
    total=0
    for changed in combinations(range(9),k):
        held=0
        for d,b in enumerate(intercepts):
            if d not in changed:held|=LINES[d][b]
        def complete(i,points):
            if points.bit_count()>36:return 0
            if i==k:return int(points.bit_count()==36)
            d=changed[i]
            return sum(complete(i+1,points|line) for b,line in enumerate(LINES[d]) if b!=intercepts[d])
        total+=complete(0,held)
    return total


def small_classification():
    rows=[]
    for intercepts,outside,_ in envelopes(6):
        if outside.bit_count()!=22:continue
        points=FULL^outside
        definitions=list(defining_tuples(points))
        affine=min(line_key(bs,False) for bs in definitions)
        semi=min(line_key(bs,True) for bs in definitions)
        km=any(km_completions(bs) for bs in definitions)
        two=switch_count(intercepts,2)
        three=switch_count(intercepts,3)
        shape=spectrum(intercepts)
        kind='KM arc' if km else 'two translations' if two else 'three translations' if three else 'other'
        rows.append(dict(affine=affine,semilinear=semi,intercepts=intercepts,
                         type=kind,definitions=len(definitions),two=two,three=three,
                         multiplicities=[shape[i] for i in range(5)]))
    return rows


def atlas():
    rows=small_classification()
    result=[]
    for kind in ('two translations','three translations','KM arc'):
        reps=sorted({r['semilinear'] for r in rows if r['type']==kind})
        for i,bs in enumerate(reps,1):
            shape=spectrum(bs)
            result.append(dict(type=kind,number=i,intercepts=bs,
                               multiplicities=[shape[k] for k in range(5)]))
    return dict(order=8,polynomial='x^3+x^2+1',configurations=result)


def field_example(q):
    from finite_field import field
    add,multiply=field(q)
    if q<8 or q&(q-1):raise ValueError('use an even prime power at least eight')
    pts=[(x,y) for x in range(q) for y in range(q)]
    def members(d,b):
        if d==q:return {(x,y) for x,y in pts if x==b}
        return {(x,y) for x,y in pts if add(y,multiply(d,x))==b}
    lines=[[members(i,b) for b in range(q)] for i in range(q+1)]
    original=[multiply(t,t) for t in range(q)]+[0]
    def chosen(bs):return [group[b] for b,group in zip(bs,lines)]
    old=set().union(*chosen(original))
    if len(old)!=q*(q+1)//2:raise AssertionError('starting size')
    x,y=next(p for p in pts if p not in old)
    bs=original.copy();bs[0]=y;bs[1]=add(x,y)
    active=chosen(bs);new=set().union(*active)
    odd=sum(sum(p in g for g in active)%2 for p in pts)
    full=sum(group<=new for rd in lines for group in rd)
    assert (len(new),odd,full)==(q*(q+1)//2+q-2,4*q-8,q+1)
    return len(new),odd,full,bs


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--json',type=Path)
    p.add_argument('--fields',type=int,nargs='*',default=[8,16])
    args=p.parse_args()
    rows=small_classification()
    for kind in sorted({r['type'] for r in rows}):
        sample=[r for r in rows if r['type']==kind]
        print(kind,'line orbits',len(sample),'affine point orbits',len({r['affine'] for r in sample}),
              'semilinear point orbits',len({r['semilinear'] for r in sample}),
              'presentations per set',sorted({r['definitions'] for r in sample}))
    for q in args.fields:
        size,odd,lines,intercepts=field_example(q)
        print('Order',q,'points',size,'odd multiplicities',odd,'contained lines',lines)
    if args.json:args.json.write_text(json.dumps(rows,indent=2)+'\n')
