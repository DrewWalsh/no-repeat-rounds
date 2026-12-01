"""Reproduce ten-round schedules for 26 through 32 people at eight tables."""

from itertools import combinations
import json

from construct import HERE, as_words, save, schedule_from_words
from verify import verify


# Departures use one-based positions in the immediately preceding source specified.
# Keep the other names in order and append the indicated zero-based table itineraries.
EXCHANGES = (
    (32,(1,2,6,13),('0075410101',)),
    (32,(9,17,23,25,26),('3732601757',)),
    (28,(3,6,12,28),('0222422222','3735416705','1752651457')),
    (27,(1,2,8,15,25),('7511626314','0220211222','4563400620','0072520101')),
)


def build():
    base = json.loads((HERE/'designs/aguado32.json').read_text(encoding='utf-8'))
    verify(base)
    schedules = {32:base}
    rows = as_words(base)
    pair = next((a,b) for a,b in combinations(range(32),2)
                if all(x!=y for x,y in zip(rows[a],rows[b])))
    for remove in (pair,pair[:1]):
        subset = [row for i,row in enumerate(rows) if i not in remove]
        schedules[len(subset)] = schedule_from_words(subset,8,
            "Deleting members of a pair who never meet in Aguado’s 32-person schedule.",base['source'])
    for start,removed,tracks in EXCHANGES:
        rows = [row for p,row in enumerate(as_words(schedules[start]),1) if p not in removed]
        rows.extend(tuple(map(int,track)) for track in tracks)
        schedules[len(rows)] = schedule_from_words(rows,8,
            f'An itinerary exchange in the {start}-person seating derived from Aguado’s design.',base['source'])
    return schedules


if __name__=='__main__':
    for n,item in sorted(build().items()):
        save(item)
        print(f'{n} people, {len(item["rounds"])} rounds, {verify(item)} distinct pairs.')
