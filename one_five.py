"""Expand Kirkman packings with one quintuple and verify their specified table sizes."""

import argparse
import json
from itertools import combinations
from pathlib import Path

from construct import HERE, orbit_rounds
from verify import verify


def check(path, report=True):
    starter = json.loads(path.read_text(encoding='utf-8'))
    n = starter['players']
    q, rem = divmod(n-5, 3)
    if rem or starter['tables']!=q+1:
        raise ValueError('the roster must accommodate one quintuple and the remaining triples')
    rounds = starter['rounds'] if isinstance(starter['rounds'],list) else orbit_rounds(starter)
    item = dict(players=n,tables=q+1,tableSizes=[5]+[3]*q,rounds=rounds)
    pairs = verify(item, [5]+[3]*q)
    met = {e for rd in item['rounds'] for table in rd for e in combinations(sorted(table),2)}
    missing = set(combinations(range(1,n+1),2))-met
    if report:
        print(f'{n} people, {len(item["rounds"])} rounds, {pairs} distinct meetings and {len(missing)} absent pairs.')
    return item,missing


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs='*',type=Path)
    files=p.parse_args().files or sorted((HERE/'designs').glob('one-five-*.json'))
    for path in files:
        check(path)
