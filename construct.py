"""Build small balanced schedules from affine planes and published packing arrays."""

import json
from itertools import combinations
from pathlib import Path

from verify import verify


HERE = Path(__file__).parent
SADHU = 'https://arxiv.org/html/2608.01606v3#S6'
HILL = 'https://sites.math.rutgers.edu/~zeilberg/akherim/RHcoding.pdf#page=132'


def affine(q, holes, width=None):
    """Use columns of AG(2,q) and truncate one of them; q is prime or four."""
    width = q if width is None else width
    if not 2 <= width <= q:
        raise ValueError('grid width must lie between two and the field order')
    if q != 4 and (q < 2 or any(q % d == 0 for d in range(2, int(q ** 0.5) + 1))):
        raise ValueError('implemented field orders are primes and four')
    if not 0 <= holes < q:
        raise ValueError('holes must be between zero and q−1')

    def intercept(x, y, slope):
        if q != 4:
            return (y - slope * x) % q
        # Elements of GF(4) are binary polynomials modulo x²+x+1.
        product = (x if slope & 1 else 0) ^ (x << 1 if slope & 2 else 0)
        return y ^ product ^ (7 if product & 4 else 0)

    words = []
    for x in range(width):
        for y in range(q):
            if x == 0 and y < holes:
                continue
            row = tuple(intercept(x, y, m) for m in range(q))
            words.append(row + (x,) if width == q and holes <= 1 else row)
    return words


def hexary31():
    # The six columns of the 31-row mathematical witness in Sadhu, section 6.
    columns = (
        '0000001111122222333334444455555',
        '0123450234501345012450123501234',
        '0123451023424150354024035153102',
        '0123452145053012405311402332450',
        '0123453410240521243505310415023',
        '0123454502115203530143241020345',
    )
    return [tuple(int(s) for s in row) for row in zip(*columns, strict=True)]


def hexary18():
    # Sadhu's eight-column example, transposed. Its leave is a perfect matching.
    columns = (
        '301323424041515250',
        '033123240441152550',
        '031332244014155205',
        '303132420414512505',
        '301452405132503124',
        '034125041523503124',
        '034125405132051342',
        '301452041523051342',
    )
    return [tuple(int(s) for s in row) for row in zip(*columns, strict=True)]


def pairs_at_six_tables(n):
    """Equitably color a round-robin tournament so each round has n−6 pairs."""
    per_round = n-6
    number, leftovers = divmod(n*(n-1)//2, per_round)
    wheel = list(range(1, n+1)) + ([0] if n%2 else [])
    colors = []
    for _ in range(len(wheel)-1):
        colors.append({tuple(sorted((a,b))) for a,b in zip(wheel,wheel[::-1])
                       if a<b and a and b})
        wheel = wheel[:1] + wheel[-1:] + wheel[1:-1]
    for color in colors:
        for pair in sorted(color)[:leftovers]:
            color.remove(pair)
            leftovers -= 1
        if not leftovers:
            break
    colors.extend(set() for _ in range(number-len(colors)))
    while any(len(color)>per_round for color in colors):
        high = next(c for c in colors if len(c)>per_round)
        low = next(c for c in colors if len(c)<per_round)
        unexplored = high | low
        while unexplored:
            edge = min(unexplored)
            component,vertices = {edge},set(edge)
            while True:
                more = {pair for pair in unexplored-component if vertices.intersection(pair)}
                if not more:
                    break
                component.update(more)
                vertices.update(v for pair in more for v in pair)
            unexplored -= component
            if len(component & high)>len(component & low):
                high.symmetric_difference_update(component)
                low.symmetric_difference_update(component)
                break
        else:
            raise ArithmeticError('alternating path missing from unequal matchings')
    rounds=[]
    for color in colors:
        used={v for edge in color for v in edge}
        rounds.append([list(edge) for edge in sorted(color)]+[[v] for v in range(1,n+1) if v not in used])
    item=dict(players=n,tables=6,rounds=rounds,construction='Round-robin matchings balanced by alternating paths.')
    verify(item)
    return item


def hexary34():
    # Hill, theorem 10.15. Each repeated ordered symbol pair occurs twice.
    # Remove opposite occurrences so that both affected rows and columns differ.
    left = ('123456', '214365', '346512', '435621', '562143', '651234')
    right = ('123456', '345612', '214365', '651243', '436521', '562134')
    return [(x, y, int(left[x][y]) - 1, int(right[x][y]) - 1)
            for x in range(6) for y in range(6) if (x, y) not in {(5, 4), (0, 3)}]


def truncate(words, players, tables):
    """Find a subset having the prescribed sizes simultaneously in every round."""
    big, rem = divmod(players, tables)
    largest = big + bool(rem)
    rounds = len(words[0])
    bins = [[0] * tables for _ in range(rounds)]
    for row in words:
        for i, symbol in enumerate(row):
            bins[i][symbol] += 1
    removed = set()

    def find(start, remaining):
        if not remaining:
            return all(big <= value <= largest for counts in bins for value in counts)
        for counts in bins:
            if sum(max(0, value - largest) for value in counts) > remaining:
                return False
        for index in range(start, len(words) - remaining + 1):
            row = words[index]
            if any(bins[i][s] <= big for i, s in enumerate(row)):
                continue
            for i, s in enumerate(row):
                bins[i][s] -= 1
            removed.add(index)
            if find(index + 1, remaining - 1):
                return True
            removed.remove(index)
            for i, s in enumerate(row):
                bins[i][s] += 1
        return False

    if find(0, len(words) - players):
        return [row for i, row in enumerate(words) if i not in removed]
    return None


def schedule_from_words(words, tables, construction, source=None):
    rounds = [[[p for p, row in enumerate(words, 1) if row[i] == table]
               for table in range(tables)] for i in range(len(words[0]))]
    item = dict(players=len(words), tables=tables, construction=construction, rounds=rounds)
    if source:
        item['source'] = source
    verify(item)
    return item


def as_words(schedule):
    words=[[] for _ in range(schedule['players'])]
    for round_ in schedule['rounds']:
        for symbol, table in enumerate(round_):
            for p in table:
                words[p-1].append(symbol)
    return words


def orbit_rounds(starter):
    """Apply a player permutation to the given seating for the requested rounds."""
    image = [0]
    for length in starter['cycles']:
        start = len(image)
        image.extend(start+(i+1)%length for i in range(length))
    if len(image) != starter['players']+1:
        raise ValueError('cycle lengths do not match the roster')
    all_rounds = list(starter.get('fixedRounds', []))
    initial = starter['starters'] if 'starters' in starter else [starter['starter']]
    for round_ in initial:
        for _ in range(starter.get('period', starter['rounds'])):
            all_rounds.append(round_)
            round_ = [sorted(image[p] for p in group) for group in round_]
    if len(all_rounds) != starter['rounds']:
        raise ValueError('developed round count does not match the certificate')
    return all_rounds


def develop(starter):
    item = dict(players=starter['players'], tables=starter['tables'],
                construction='A seating developed by a cyclic permutation of the participants.',
                rounds=orbit_rounds(starter))
    verify(item)
    return item


def save(schedule, output=None):
    directory = output or HERE / 'schedules'
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f'{schedule["players"]}-{schedule["tables"]}.json'
    if path.exists():
        existing = json.loads(path.read_text(encoding='utf-8'))
        verify(existing)
        if len(existing['rounds']) >= len(schedule['rounds']):
            return
    # One line per round keeps the table allocation legible in a plain-text editor.
    metadata = {k: v for k, v in schedule.items() if k != 'rounds'}
    lines = [json.dumps(metadata, indent=2, ensure_ascii=False).rstrip()[:-2] + ',',
             '  "rounds": [']
    lines.extend('    ' + json.dumps(round_) + (',' if i+1 < len(schedule['rounds']) else '')
                 for i, round_ in enumerate(schedule['rounds']))
    path.write_text('\n'.join(lines + ['  ]', '}', '']), encoding='utf-8')
    print(f'{path.stem}: {len(schedule["rounds"])} rounds')


def main():
    for q in (4, 5):
        for h in range(q):
            save(schedule_from_words(affine(q, h), q, 'Affine-plane line classes with a vertical column truncated.'))
    for q, width in ((5, 4), (7, 5)):
        for h in range(q):
            save(schedule_from_words(affine(q, h, width), q, 'Parallel lines through a truncated rectangular grid over a prime field.'))
    for n in range(7,13):
        save(pairs_at_six_tables(n))
    for n in range(16,19):
        save(schedule_from_words(truncate(hexary18(),n,6),6,'Balanced subset of Sadhu’s eight-column array.',SADHU))
    for players in range(25, 32):
        candidate = truncate(hexary31(), players, 6)
        if candidate:
            save(schedule_from_words(candidate, 6, 'Balanced subset of Sadhu’s 31-row packing array.', SADHU))
    for players in range(32, 35):
        candidate = truncate(hexary34(), players, 6)
        if candidate:
            save(schedule_from_words(candidate, 6, 'Opposite duplicate occurrences removed from Hill’s two Latin squares; further rows removed as needed.', HILL))
    for players in (35, 36):
        words = [(x, y, (x+y) % 6) for x in range(6) for y in range(6)][:players]
        save(schedule_from_words(words, 6, 'Rows, columns and modular sums on a six-by-six grid.'))
    for path in sorted((HERE / 'starters').glob('*.json')):
        item=develop(json.loads(path.read_text(encoding='utf-8')))
        save(item)
        if (item['players'],item['tables']) == (24,6):
            for n in (21,22,23):
                words=truncate(as_words(item),n,6)
                save(schedule_from_words(words,6,'Removing mutually unacquainted people from the 24-person seven-round schedule.'))


if __name__ == '__main__':
    main()
