"""Build small balanced schedules from affine planes and published packing arrays."""

import json
from itertools import combinations
from pathlib import Path

from verify import verify


HERE = Path(__file__).parent
SADHU = 'https://arxiv.org/html/2608.01606v3#S6'
HILL = 'https://sites.math.rutgers.edu/~zeilberg/akherim/RHcoding.pdf#page=132'


def affine(q, holes, width=None):
    """Use columns of AG(2,q) and truncate one of them for a prime power q."""
    width = q if width is None else width
    if not 2 <= width <= q:
        raise ValueError('grid width must lie between two and the field order')
    from finite_field import field
    subtract,multiply = field(q)
    if not 0 <= holes < q:
        raise ValueError('holes must be between zero and q−1')

    words = []
    for x in range(width):
        for y in range(q):
            if x == 0 and y < holes:
                continue
            row = tuple(subtract(y,multiply(m,x)) for m in range(q))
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


def pair_rounds(n, tables):
    """Equitably color the complete graph so each round has n−tables pairs."""
    if not tables < n <= 2*tables:
        raise ValueError('pair rounds require groups of one or two')
    per_round = n-tables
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
    item=dict(players=n,tables=tables,rounds=rounds,construction='Round-robin matchings balanced by alternating paths.')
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
    if 'group' in starter:
        from group_actions import group_rounds
        return group_rounds(starter)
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
    if 'group' in starter:
        item['construction']='A starting seating developed under the '+starter['group']+' group action.'
    if 'source' in starter:
        item['source'] = starter['source']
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
    path.write_text('\n'.join(lines + ['  ]', '}', '']), encoding='utf-8', newline='\n')
    print(f'{path.stem}: {len(schedule["rounds"])} rounds')


def main():
    from eight_tables import build as eight_table_schedules
    for item in eight_table_schedules().values():
        save(item)
    catalogue = json.loads((HERE/'designs/unitals28.json').read_text(encoding='utf-8'))
    third = next(item for item in catalogue['resolutions'] if item['id'] == 'R3')
    words25 = [tuple(map(int,word)) for i,word in enumerate(third['words'],1)
               if i not in (1,2,25,27)]
    words25.append((0,6,0,1,5,1,0,1,4))
    seed25 = schedule_from_words(words25,7,'Four people in resolution R3 on 28 points replaced by one new itinerary.',catalogue['doi'])
    save(seed25)
    from inflate import lift
    save(lift(seed25,1))
    from frame_lift import lift as frame_lift
    for weight in (8,9):
        save(frame_lift(seed25,weight))
    for q in (3, 4, 5, 7, 8, 9):
        for h in range(q):
            save(schedule_from_words(affine(q, h), q, 'Affine-plane line classes with a vertical column truncated.'))
    for q, width in ((4, 3), (5, 4), (7, 4), (7, 5), (7, 6)):
        for h in range(q):
            save(schedule_from_words(affine(q, h, width), q, 'Parallel lines through a truncated rectangular grid over a finite field.'))
    for q in (8,9,11):
        save(schedule_from_words(affine(q,0,q-1),q,'Nonvertical parallel lines on q−1 columns of an affine plane over a finite field.'))
    for q in range(2,8):
        for n in range(q+1,2*q+1):
            save(pair_rounds(n,q))
    from maximal_arc import arc28, truncated_arc
    for n in (24,25,26):
        save(schedule_from_words(truncated_arc(n),7,'Eight parallel classes of a Denniston arc after removing people from one omitted block.',
                                 'https://arxiv.org/abs/1606.00697'))
    for n in (27,28):
        save(schedule_from_words(arc28()[:n],7,'Secants of a degree-four Denniston arc in the affine plane of order eight.',
                                 'https://arxiv.org/abs/1606.00697'))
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
        if (item['players'],item['tables']) == (21,7):
            words = as_words(item)
            save(schedule_from_words(words[:-1],7,'Removal of one person from a Kirkman triple system on 21 people.'))
            for n in (18,19):
                omitted = [i for i,w in enumerate(words) if w[-1] == 0][:21-n]
                shortened = [w[:-1] for i,w in enumerate(words) if i not in omitted]
                save(schedule_from_words(shortened,7,'Nine classes of a 21-person Kirkman triple system with a block truncated.'))


if __name__ == '__main__':
    main()
