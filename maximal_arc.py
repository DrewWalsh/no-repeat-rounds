"""The 28-point Denniston maximal arc in the affine plane over GF(8)."""


def mul(a, b):
    product = 0
    while b:
        if b & 1:
            product ^= a
        a <<= 1
        if a & 8:
            a ^= 0b1011  # x³+x+1
        b >>= 1
    return product


def arc28():
    points = [(x,y) for x in range(8) for y in range(8)
              if (mul(x,x) ^ mul(x,y) ^ mul(y,y)) in (0,1,2,3)]
    assert len(points) == 28
    rows = [[] for _ in points]
    for slope in range(9):
        values = [x if slope == 8 else y ^ mul(slope,x) for x,y in points]
        # Each direction has seven four-person lines and one disjoint line.
        symbols = sorted(set(values))
        assert len(symbols) == 7 and all(values.count(s) == 4 for s in symbols)
        for row, value in zip(rows, values):
            row.append(symbols.index(value))
    return rows


def truncated_arc(n):
    """Delete members of one block and omit that block's parallel class."""
    if n not in (24,25,26):
        raise ValueError('choose a roster from 24 through 26')
    words = arc28()
    removed = {i for i,row in enumerate(words) if row[-1] == 0}
    removed = set(sorted(removed)[:28-n])
    return [row[:-1] for i,row in enumerate(words) if i not in removed]


def near_schedule(n):
    """Keep all nine classes and move individuals to balance the damaged class."""
    from construct import schedule_from_words
    all_words = arc28()
    removed = [i for i,row in enumerate(all_words) if row[-1] == 0][:28-n]
    surviving = [row for i,row in enumerate(all_words) if i not in removed]
    entry = schedule_from_words([row[:-1] for row in surviving],7,'Truncated Denniston arc.')
    last = [[p for p,row in enumerate(surviving,1) if row[-1] == t] for t in range(7)]
    small = last[0]
    for other in last[1:]:
        if len(small) == 3:
            break
        small.append(other.pop())
    entry['rounds'].append(last)
    entry['construction'] = 'Imperfect nine-round seed from one truncated arc block.'
    return entry


if __name__ == '__main__':
    import argparse
    import json
    from pathlib import Path
    parser = argparse.ArgumentParser(description='Write a deliberately imperfect candidate for a repair search.')
    parser.add_argument('players',type=int,choices=(24,25,26))
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(near_schedule(args.players)),encoding='utf-8')
