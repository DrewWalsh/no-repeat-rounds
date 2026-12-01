"""Classify small unions of nine lines in AG(2,8), then seat outside that geometry."""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path
import argparse,json
from time import monotonic

from finite_field import field
from verify import verify

_,MUL=field(8)
MULT=[[MUL(a,b) for b in range(8)] for a in range(8)]
DIV=[[next((x for x in range(8) if MULT[b][x]==a),0) for b in range(8)] for a in range(8)]
DIRS=((1,0),)+tuple((m,1) for m in range(8))
FULL=(1<<64)-1
def line_value(line,p):
    a,b=DIRS[line]
    return MULT[a][p//8]^MULT[b][p%8]
LINES=tuple(tuple(sum(1<<p for p in range(64) if line_value(i,p)==v) for v in range(8)) for i in range(9))
def bits(m):
    while m:
        b=m&-m;yield b.bit_length()-1;m^=b

@lru_cache(None)
def normalized_maps():
    maps=[]
    for u,v,w in permutations(range(9),3):
        co={}
        for a in range(8):
            for b in range(8):
                pair=tuple(MULT[a][i]^MULT[b][j] for i,j in zip(DIRS[u],DIRS[v]))
                if pair in DIRS:co[DIRS.index(pair)]=(a,b)
        c,d=co[w]
        action=[]
        for k in range(9):
            a,b=co[k]
            x,y=DIV[a][c],DIV[b][d]
            # With X=c(l_u-b_u)/e, Y=d(l_v-b_v)/e, each image has
            # normalized equation X=constant or mX+Y=constant.
            line=0 if not y else 1+DIV[x][y]
            scale=x if not y else y
            action.append((line,a,b,scale))
        maps.append((u,v,w,c,d,action))
    return maps

def normal_forms(bs):
    for u,v,w,c,d,mapping in normalized_maps():
        e=bs[w]^MULT[c][bs[u]]^MULT[d][bs[v]]
        if not e:continue
        out=[0]*9
        for k,(line,a,b,scale) in enumerate(mapping):
            out[line]=DIV[bs[k]^MULT[a][bs[u]]^MULT[b][bs[v]]][MULT[e][scale]]
        yield tuple(out)


@lru_cache(None)
def envelopes(defect):
    if not 0<=defect<=12:raise ValueError('unsupported line defect')
    seen=set();reps=[]
    def visit(bs,union,loss):
        r=len(bs)
        if r<9:
            for intercept,mask in enumerate(LINES[r]):
                newloss=loss+r-(union&mask).bit_count()
                if newloss<=defect:visit(bs+(intercept,),union|mask,newloss)
            return
        if bs in seen:return
        images=set(normal_forms(bs))
        assert bs in images and not seen.intersection(images)
        seen.update(images);reps.append((bs,FULL^union,len(images)))
    visit((0,0,1),LINES[0][0]|LINES[1][0]|LINES[2][1],0)
    return reps

@lru_cache(None)
def table_choices(sizes, outsiders, disjoint):
    if max(sizes)>4 or min(sizes)<3-outsiders or sum(max(0,3-v) for v in sizes)>outsiders:
        return ()
    available=[i for i,v in enumerate(sizes) if v<4]
    choices=[]
    for tables in product(available,repeat=outsiders):
        if disjoint and len(set(tables))<outsiders:continue
        if not all(3<=s+tables.count(i)<=4 for i,s in enumerate(sizes)):continue
        shared=sum(1<<e for e,(i,j) in enumerate(combinations(range(outsiders),2)) if tables[i]==tables[j])
        choices.append((tables,shared))
    return tuple(choices)


def additions(people,ordinary,sets,outsiders,disjoint=False):
    n=len(ordinary)
    domains=[]
    for rd in sets:
        choices=table_choices(tuple(x.bit_count() for x in rd),outsiders,disjoint)
        if not choices:return None
        domains.append([(p,tuple(rd[i] for i in p),e) for p,e in choices])
    domains[0]=[x for x in domains[0] if x[0]==tuple(sorted(x[0]))]
    def solve(rest,covered,shared):
        if not rest:return {}
        options=[]
        for r in rest:
            valid=[(p,mask,e) for p,mask,e in domains[r] if not e&shared
                   and all(not (u&v) for u,v in zip(covered,mask))]
            if not valid:return None
            options.append((len(valid),r,valid))
        _,r,valid=min(options)
        for p,mask,e in valid:
            result=solve(rest-{r},tuple(u|v for u,v in zip(covered,mask)),shared|e)
            if result is not None:
                result[r]=p
                return result
    extra=solve(set(range(9)),(0,)*outsiders,0)
    if extra is None:return None
    named={x:i+1 for i,x in enumerate(ordinary)}
    rounds=[]
    for r,groups in enumerate(sets):
        tables=[[named[x] for x in bits(group)] for group in groups]
        for i,t in enumerate(extra[r]):tables[t].append(n+i+1)
        rounds.append(tables)
    item=dict(players=people,tables=7,rounds=rounds,
              construction='Ordinary people are affine points over the eight-element field, followed by independently assigned new itineraries.')
    verify(item)
    return item

def search(people,outsiders,output=None,disjoint=False):
    ordinary=people-outsiders
    reps=envelopes(28-ordinary)
    stats=Counter();started=monotonic()
    for k,(bs,allowed,multiplicity) in enumerate(reps):
        lines=tuple(tuple(mask for v,mask in enumerate(row) if v!=empty) for row,empty in zip(LINES,bs))
        for omit in combinations(bits(allowed),allowed.bit_count()-ordinary):
            stats['point subsets']+=1
            points=allowed^sum(1<<x for x in omit)
            blocks=[]
            for rd in lines:
                groups=tuple(g&points for g in rd)
                if not table_choices(tuple(g.bit_count() for g in groups),outsiders,disjoint):break
                blocks.append(groups)
            if len(blocks)<9:continue
            stats['size profiles']+=1
            res=additions(people,list(bits(points)),blocks,outsiders,disjoint)
            if res:
                stats['witnesses']+=1
                print('Witness',k,bs,omit,stats,flush=True)
                if output:output.write_text(json.dumps(res)+'\n')
                return stats
    print('Finished',people,outsiders,dict(stats),f'{monotonic()-started:.1f}s',flush=True)
    return stats

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--defect',type=int,default=4)
    p.add_argument('--people',type=int);p.add_argument('--outsiders',type=int,default=1)
    p.add_argument('--output',type=Path);p.add_argument('--disjoint',action='store_true')
    a=p.parse_args()
    if a.people is None:
        counts=Counter();normalized=Counter()
        for _,s,m in envelopes(a.defect):counts[28-s.bit_count()]+=1;normalized[28-s.bit_count()]+=m
        print('Orbit counts',counts,'normalized arrangements',normalized)
    else:search(a.people,a.outsiders,a.output,a.disjoint)
