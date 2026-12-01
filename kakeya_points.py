"""Independent orbit count on point bitmaps, using generators of the affine group."""
from collections import Counter
from functools import lru_cache
from itertools import product
import argparse


def product8(a,b):
    value=0
    while b:
        if b&1:value^=a
        b>>=1;a<<=1
        if a&8:a^=13
    return value


def affine_check(q=8,size=42):
    if q==8:multiply=product8
    elif q==4:
        def multiply(a,b):
            prod=0
            while b:
                if b&1:prod^=a
                b>>=1;a<<=1
                if a&4:a^=7
            return prod
    else:raise ValueError('independent check supports orders four and eight')
    order=range(q)
    def action(fn):
        table=[]
        for x in order:
            row=[0]*(1<<q)
            for bits in range(1,1<<q):
                b=bits&-bits;u,v=fn(x,b.bit_length()-1)
                row[bits]=row[bits^b]|1<<(q*u+v)
            table.append(row)
        return table
    mult=[action(lambda x,y:(y,x)),action(lambda x,y:(x^y,y)),action(lambda x,y:(multiply(2,x),y))]
    field=action(lambda x,y:(multiply(x,x),multiply(y,y)))
    trans={(a,b):action(lambda x,y:(x^a,y^b)) for a,b in product(order,repeat=2)}
    def move(pts,T):
        out=0
        for i in order:
            out|=T[i][pts&((1<<q)-1)];pts>>=q
        return out
    vertical=[sum(1<<(q*x+y) for y in order) for x in order]
    horizontal=[sum(1<<(q*x+y) for x in order) for y in order]
    def norm(points):
        xs=[i for i,line in enumerate(vertical) if line&points==line]
        ys=[i for i,line in enumerate(horizontal) if line&points==line]
        return min(points if x==y==0 else move(points,trans[x,y]) for x,y in product(xs,ys))
    rest=[[sum(1<<(q*x+(multiply(s,x)^b)) for x in order) for b in order] for s in range(1,q)]
    keys=set();normalized=0
    def visit(d,points):
        nonlocal normalized
        if points.bit_count()>size:return
        if d==len(rest):
            if points.bit_count()==size:
                keys.add(norm(points));normalized+=1
        else:
            for g in rest[d]:visit(d+1,points|g)
    visit(0,vertical[0]|horizontal[0])
    def orbits(gens):
        remaining=keys.copy();sizes=Counter()
        while remaining:
            first=remaining.pop();queue=[first];k=0
            while queue:
                current=queue.pop();k+=1
                for g in gens:
                    nxt=norm(move(current,g))
                    if nxt not in keys:raise AssertionError('a group generator left the census')
                    if nxt in remaining:remaining.remove(nxt);queue.append(nxt)
            sizes[k]+=1
        return sizes
    linear=orbits(mult);semilinear=orbits(mult+[field])
    return normalized,len(keys),linear,semilinear


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--order',type=int,default=8);p.add_argument('--size',type=int,default=42)
    a=p.parse_args();n,k,affine,semi=affine_check(a.order,a.size)
    print('Presentations with x=0 and y=0',n,'point sets up to translation',k)
    print('Affine point orbits',sum(affine.values()),sorted(affine.items()))
    print('Semilinear point orbits',sum(semi.values()),sorted(semi.items()))
