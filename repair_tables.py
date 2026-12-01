"""Repair an imperfect seating by freeing individual tables across several rounds."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import random

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Solver

from construct import orbit_rounds, save
from repair import meetings
from verify import verify


def thaw(rounds, keep, rng):
    order = [(r,t) for r,round_ in enumerate(rounds) for t in range(len(round_))]
    rng.shuffle(order)
    fixed, used = [[] for _ in rounds], set()
    for r,t in order:
        if len(fixed[r]) >= keep:
            continue
        table = rounds[r][t]
        pairs = meetings([table])
        if not (used & pairs):
            fixed[r].append(table)
            used |= pairs
    return fixed,used


def replacement(n, q, rounds, fixed, used, budget, leave=None):
    roster=set(range(1,n+1))
    k,big=divmod(n,q)
    cnf,pool=CNF(),IDPool()
    records, by_pair, preferred = [],{},[]
    if leave is not None and used & leave:
        return None
    forbidden = used if leave is None else used | leave
    for r,held in enumerate(fixed):
        free=sorted(roster-{p for table in held for p in table})
        sizes=Counter({k:q-big})
        if big:
            sizes[k+1]=big
        sizes.subtract(map(len,held))
        table_vars = []
        by_player={p:[] for p in free}
        original={tuple(sorted(g)) for g in rounds[r]}
        for size,count in sizes.items():
            if not count:
                continue
            by_size=[]
            for group in combinations(free,size):
                pairs=list(combinations(group,2))
                if any(e in forbidden for e in pairs):
                    continue
                v=pool.id((r,group))
                for e in pairs:
                    by_pair.setdefault(e,[]).append(v)
                for person in group:
                    by_player[person].append(v)
                by_size.append(v)
                table_vars.append((v,group))
                if group in original:
                    preferred.append(v)
            if len(by_size)<count:
                return None
            if len(sizes)>1 and size==k+1:
                cnf.extend(CardEnc.equals(by_size,bound=count,vpool=pool,encoding=EncType.seqcounter))
        for vars_ in by_player.values():
            if not vars_:
                return None
            cnf.extend(CardEnc.equals(vars_,bound=1,vpool=pool,encoding=EncType.seqcounter))
        records.append(table_vars)
    for vars_ in by_pair.values():
        if len(vars_)>1:
            cnf.extend(CardEnc.atmost(vars_,bound=1,vpool=pool,encoding=EncType.seqcounter))
    if leave is not None:
        for pair in combinations(sorted(roster),2):
            if pair not in forbidden:
                options = by_pair.get(pair)
                if not options:
                    return None
                cnf.append(options)
    with Solver(name='cadical195',bootstrap_with=cnf) as solver:
        solver.set_phases(preferred)
        solver.conf_budget(budget)
        if solver.solve_limited() is not True:
            return None
        truth={lit for lit in solver.get_model() if lit>0}
    result=[held+[list(g) for v,g in available if v in truth]
            for held,available in zip(fixed,records,strict=True)]
    item=dict(players=n,tables=q,rounds=result,construction='Candidate tables retained across rounds and remaining seats completed by exact cover.')
    verify(item)
    return item


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidate',type=Path)
    p.add_argument('--keep',type=int,nargs='+',default=[4,3,2])
    p.add_argument('--trials',type=int,default=25)
    p.add_argument('--conflicts',type=int,default=3000)
    p.add_argument('--seed',type=int,default=1)
    a=p.parse_args()
    x=json.loads(a.candidate.read_text())
    rounds=orbit_rounds(x) if isinstance(x['rounds'],int) else x['rounds']
    rng=random.Random(a.seed)
    for i in range(a.trials):
        keep=a.keep[i%len(a.keep)]
        fixed,used=thaw(rounds,keep,rng)
        item=replacement(x['players'],x['tables'],rounds,fixed,used,a.conflicts)
        if item:
            save(item)
            print(f'Valid schedule on trial {i+1}, {keep} fixed tables per round.')
            break
    else:
        print(f'No completion found in {a.trials} sampled neighborhoods.')
