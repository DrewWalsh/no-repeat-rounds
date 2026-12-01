"""Export verified rounds and their upper-bound evidence for the public notebook."""

import argparse
import json
from math import comb
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from construct import HERE
from perfect_matching import obstruction
from verify import verify


REPO = 'https://github.com/DrewWalsh/no-repeat-rounds'
PAPER = 'https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf'
HEXARY = 'https://arxiv.org/abs/2608.01606'


def evidence(n, q):
    k, extra = divmod(n,q)
    arithmetic = comb(n,2) // ((q-extra)*comb(k,2)+extra*comb(k+1,2))
    if (n,q) == (13,4):
        return 4, 'Five rounds would require two disjoint one-factorizations of the six-letter graph.', REPO+'/blob/master/thirteen.md'
    if q == 4 and n in (11,12):
        return 4, 'Every first-two-round arrangement was enumerated, and none has three compatible further rounds.', REPO+'/blob/master/atlas.md'
    if q == 5 and n in (17,18,19):
        return 5, 'All possible first-two-round grids and their compatible continuations were enumerated.', REPO+'/blob/master/small-cases.md'
    if (n,q) == (20,5):
        return 5, 'The six-round equal-group case was ruled out in earlier work.', 'https://www.mdpi.com/2073-8994/13/1/13#sec4-symmetry-13-00013'
    if (n,q) == (19,6):
        return 7, 'An eight-column packing array on six symbols has at most 18 rows.', HEXARY
    if q == 6 and 25 <= n <= 36:
        if n <= 31:
            return 6, 'A seven-column packing array on six symbols has at most 24 rows.', HEXARY
        if n <= 34:
            return 4, 'A five-column packing array on six symbols has at most 31 rows.', HEXARY
        return 3, 'A four-column packing array on six symbols has at most 34 rows.', HEXARY
    if n == q*(q-1) and obstruction(q):
        return q, 'The extra round would make a nonsquare integer the square of a determinant.', REPO+'/blob/master/perfect-matching.md'
    if (n,q) == (56,8):
        return 8, 'A ninth round would give 28 permutations agreeing pairwise in exactly one position. The largest such set on nine labels has size 20.', REPO+'/blob/master/antipodal.md'
    h = q*q - n
    if 2 <= h < q:
        return q, 'Counting absent pairs at the tables missed by one small group excludes an extra round.', REPO+'/blob/master/empty-seats.md'
    return arithmetic, 'Counting distinct pairs gives the upper bound.', PAPER


def book():
    result = []
    for path in (HERE/'schedules').glob('*.json'):
        item = json.loads(path.read_text(encoding='utf-8'))
        pairs = verify(item)
        upper, reason, source = evidence(item['players'], item['tables'])
        if upper < len(item['rounds']):
            raise ValueError(f'an upper bound conflicts with a witness: {path.name}')
        result.append(dict(**item, upper=upper, pairs=pairs, reason=reason, upperSource=source))
    return sorted(result,key=lambda s:(s['tables'],s['players']))


def bundle(output):
    output.mkdir(parents=True,exist_ok=True)
    (output/'seating-book.json').write_text(json.dumps(book(),separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    from one_five import check as check_prescribed
    from kakeya import atlas
    prescribed=[]
    for path in sorted((HERE/'designs').glob('one-five-*.json')):
        item,absent=check_prescribed(path,report=False)
        upper=comb(item['players'],2)//(item['players']+5)
        if item['players']==23:upper=8
        prescribed.append(dict(item,id=path.stem,upper=upper,pairs=comb(item['players'],2)-len(absent),
            reason=('A ninth round would leave one absent pair, but every person has even absence degree.'
                    if item['players']==23 else 'Counting distinct pairs gives the upper bound.'),
            upperSource=REPO+'/blob/master/one-five.md'))
    for name,data in [('one-quintuple-seatings.json',prescribed),('plane-of-eight.json',atlas())]:
        (output/name).write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    sources = [p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.md','.mjs','.txt')]
    for directory in ('schedules','starters','designs'):
        sources.extend((HERE/directory).glob('*.json'))
    with ZipFile(output/'no-repeat-rounds-sources.zip', 'w') as archive:
        for path in sorted(sources):
            entry = ZipInfo('no-repeat-rounds/'+path.relative_to(HERE).as_posix(),date_time=(2026,12,1,0,0,0))
            content = path.read_text(encoding='utf-8').encode('utf-8')
            archive.writestr(entry,content,compress_type=ZIP_DEFLATED)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    bundle(parser.parse_args().directory)
