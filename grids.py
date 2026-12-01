from itertools import combinations, permutations, product


def grids(n, q):
    """One representative of each first-two-round grid, up to row and column labels."""
    k, extra = divmod(n, q)
    sizes = tuple([k+1] * extra + [k] * (q-extra))
    options = [sorted(sum(1 << i for i in c) for c in combinations(range(q), size))
               for size in sizes]
    column_maps = [a+b for a, b in product(permutations(range(extra)),
                                           permutations(range(extra, q)))]
    bit_maps = [[sum(1 << perm[i] for i in range(q) if mask & (1 << i))
                 for mask in range(1 << q)] for perm in column_maps]
    seen = set()

    def visit(rows, degrees):
        index = len(rows)
        if index == q:
            if rows in seen:
                return
            transpose = tuple(sum(1 << j for j, row in enumerate(rows) if row & (1 << i))
                              for i in range(q))
            for shape in (rows, transpose):
                for mapped in bit_maps:
                    v = tuple(mapped[r] for r in shape)
                    seen.add(tuple(sorted(v[:extra])) + tuple(sorted(v[extra:])))
            yield rows
            return
        for mask in options[index]:
            if index and sizes[index] == sizes[index-1] and mask < rows[-1]:
                continue
            after = tuple(d - ((mask >> i) & 1) for i, d in enumerate(degrees))
            if min(after) < 0 or max(after) > q-index-1:
                continue
            yield from visit(rows + (mask,), after)

    yield from visit((), sizes)


def candidate_groups(cells, size):
    """A group used after the first two rounds must be a matching in their grid."""
    def extend(first, group, used_rows, used_cols):
        if len(group) == size:
            yield group
            return
        for p in range(first, len(cells) - size + len(group) + 1):
            row, col = cells[p]
            if not (used_rows & (1 << row) or used_cols & (1 << col)):
                yield from extend(p+1, group+(p,), used_rows | (1 << row), used_cols | (1 << col))
    yield from extend(0, (), 0, 0)
