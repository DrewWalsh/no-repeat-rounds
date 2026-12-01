"""Complete cyclic starting rounds by exact cover of attendance and pair orbits."""

from itertools import combinations
from math import comb


def pair_orbits(cycles):
    image = [0]
    for length in cycles:
        start = len(image)
        image.extend(start+(i+1)%length for i in range(length))
    ids, lengths = {}, []
    for p,q in combinations(range(1,len(image)),2):
        if (p,q) in ids:
            continue
        a,b = p,q
        group = []
        while tuple(sorted((a,b))) not in ids:
            pair = tuple(sorted((a,b)))
            ids[pair] = len(lengths)
            group.append(pair)
            a,b = image[a],image[b]
        lengths.append(len(group))
    return ids,lengths


def complete(cycles, period, q, held, budget=0):
    """Return (starters or None, nodes, exhausted). Zero budget has no node limit."""
    n = sum(cycles)
    k, extra = divmod(n,q)
    sizes = {k:q-extra}
    if extra:
        sizes[k+1] = extra
    ids,lengths = pair_orbits(cycles)
    allowed = {i for i,x in enumerate(lengths) if x == period}
    requirement = len(held)*sum(count*comb(s,2) for s,count in sizes.items())
    if len(allowed) < requirement:
        return None,0,True
    must_cover_pairs = len(allowed) == requirement
    offset = n*len(held)
    remaining = [dict(sizes) for _ in held]
    free = [set(range(1,n+1)) for _ in held]
    solution = [[list(g) for g in round_] for round_ in held]

    def pair_ids(group):
        return [ids[pair] for pair in combinations(sorted(group),2)]

    for r,groups in enumerate(held):
        for group in groups:
            pairs = pair_ids(group)
            if (len(set(pairs)) != len(pairs) or not allowed.issuperset(pairs)
                    or len(set(group)) != len(group) or not free[r].issuperset(group)
                    or remaining[r].get(len(group), 0) < 1):
                return None,0,True
            free[r].difference_update(group)
            allowed.difference_update(pairs)
            remaining[r][len(group)] -= 1

    primary = {r*n+p-1 for r,people in enumerate(free) for p in people}
    if must_cover_pairs:
        primary.update(offset+i for i in allowed)
    cover = [0]*(offset+len(lengths))
    records, columns = [], []
    size_rows = {(r,s):0 for r in range(len(held)) for s in sizes}
    for r,people in enumerate(free):
        for size,count in remaining[r].items():
            if count == 0:
                continue
            for group in combinations(sorted(people),size):
                contact = pair_ids(group)
                if len(set(contact)) != len(contact) or not allowed.issuperset(contact):
                    continue
                constraint = tuple(r*n+p-1 for p in group) + tuple(offset+i for i in contact)
                bit = 1 << len(records)
                records.append((r,group))
                columns.append(constraint)
                size_rows[r,size] |= bit
                for c in constraint:
                    cover[c] |= bit
    removals = []
    for constraint in columns:
        blocked = 0
        for c in constraint:
            blocked |= cover[c]
        removals.append(blocked)
    active = sum(1 << c for c in primary)
    hits = [sum(1 << c for c in constraint) & active for constraint in columns]
    nodes = 0
    limited = False

    def visit(pending, available):
        nonlocal nodes,limited
        if not pending:
            return True
        if budget and nodes >= budget:
            limited = True
            return False
        nodes += 1
        choices = 0
        smallest = len(records)+1
        scan = pending
        while scan:
            bit = scan & -scan
            options = cover[bit.bit_length()-1] & available
            if not options:
                return False
            size = options.bit_count()
            if size < smallest:
                smallest,choices = size,options
            scan ^= bit
        while choices and not limited:
            bit = choices & -choices
            choices ^= bit
            i = bit.bit_length()-1
            r,group = records[i]
            size = len(group)
            remaining[r][size] -= 1
            tail = available & ~removals[i]
            if remaining[r][size] == 0:
                tail &= ~size_rows[r,size]
            solution[r].append(list(group))
            if visit(pending ^ hits[i],tail):
                return True
            solution[r].pop()
            remaining[r][size] += 1
        return False
    solved = visit(active,(1 << len(records))-1)
    return (solution if solved else None),nodes,not limited
