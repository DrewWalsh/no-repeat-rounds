"""Relax a cyclic candidate to a subgroup while preserving its initial seating."""

import argparse
import json
from pathlib import Path

from construct import orbit_rounds


def subgroup(candidate,period):
    # Relabel the cycles of the new generator consecutively for orbit-search.mjs.
    old=candidate.get('period',candidate['rounds'])
    if old%period:
        raise ValueError('the smaller period must divide the original')
    stride=old//period
    orbits=[]
    start=1
    for length in candidate['cycles']:
        left=set(range(length))
        while left:
            pos=min(left)
            members=[]
            while pos in left:
                left.remove(pos)
                members.append(start+pos)
                pos=(pos+stride)%length
            orbits.append(members)
        start+=length
    order=[p for orbit in orbits for p in orbit]
    new={p:i for i,p in enumerate(order,1)}
    def relabel(row): return [[new[p] for p in table] for table in row]
    all_rounds=orbit_rounds(candidate)
    frozen=len(candidate.get('fixedRounds',[]))
    initial=[relabel(all_rounds[i+j]) for i in range(frozen,len(all_rounds),old) for j in range(stride)]
    settings=dict(period=period,fixedRounds=[relabel(r) for r in all_rounds[:frozen]],initial=initial,mode='tabu')
    if 'tableSizes' in candidate:
        settings['tableSizes'] = candidate['tableSizes']
    return [len(c) for c in orbits],settings


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidate',type=Path)
    p.add_argument('period',type=int)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    cycles,config=subgroup(json.loads(a.candidate.read_text()),a.period)
    a.output.write_text(json.dumps(config),encoding='utf-8')
    print(','.join(map(str,cycles)))
