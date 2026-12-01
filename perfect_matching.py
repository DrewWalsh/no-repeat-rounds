"""Exact arithmetic checks for the square obstruction with one absent partner."""

from itertools import combinations, permutations
from math import comb, isqrt


def obstruction(q):
    """Return the required square that fails, or None. The graph theorem needs q ≥ 6."""
    if q < 6:
        return None
    exponent = (q-1)*(q-2)//2
    required = q+1 if exponent%2 else q-1
    return None if isqrt(required)**2 == required else required


def grams(q):
    # Delete the edges incident to label q. Count co-occurrences from the
    # remaining edge pairs in the complete graph on labels 0,...,q-1.
    edges = list(combinations(range(q),2))
    signed, unsigned = [], []
    for a,b in edges:
        s,u = [],[]
        for c,d in edges:
            if (a,b) == (c,d):
                s.append(q-1)
                u.append(q-1)
            elif a in (c,d) or b in (c,d):
                s.append(-1 if a == c or b == d else 1)
                u.append(1)
            else:
                s.append(0)
                u.append(2)
        signed.append(s)
        unsigned.append(u)
    return signed,unsigned


def determinant(rows):
    """Fraction-free integer elimination."""
    a = [list(row) for row in rows]
    previous = sign = 1
    for k in range(len(a)-1):
        if not a[k][k]:
            j = next((j for j in range(k+1,len(a)) if a[j][k]),None)
            if j is None:
                return 0
            a[j],a[k] = a[k],a[j]
            sign = -sign
        pivot = a[k][k]
        for i in range(k+1,len(a)):
            for j in range(k+1,len(a)):
                value = a[i][j]*pivot-a[i][k]*a[k][j]
                assert value % previous == 0
                a[i][j] = value//previous
        previous = pivot
    return sign*a[-1][-1]


def small_example():
    from construct import schedule_from_words
    # The six directed four-cycles give six people, three tables and four
    # rounds. Here the inverse pairing and both integer matrices exist.
    walks = [p for p in permutations(range(4)) if all(i != p[i] and i != p[p[i]] for i in range(4))]
    assert len(walks) == 6
    words = [[sorted(set(range(4))-{i}).index(p[i]) for i in range(4)] for p in walks]
    schedule_from_words(words,3,'The six directed four-cycles.')
    inverse = {p:tuple(p.index(i) for i in range(4)) for p in walks}
    for p in walks:
        absent = [g for g in walks if not any(a == b for a,b in zip(p,g))]
        assert absent == [inverse[p]]
    units = [p for p in walks if p < inverse[p]]
    edges = list(combinations(range(3),2))
    s = [[int(p[i]==j) - int(p[j]==i) for i,j in edges] for p in units]
    u = [[abs(value) for value in row] for row in s]
    def gram(matrix):
        return [[sum(u*v for u,v in zip(a,b)) for b in zip(*matrix)] for a in zip(*matrix)]
    assert (gram(s),gram(u)) == grams(3)
    assert determinant(gram(s)) == determinant(s)**2
    assert determinant(gram(u)) == determinant(u)**2


if __name__ == '__main__':
    small_example()
    print('Positive control: six people, three tables, four rounds, actual inverse pairs and integer factors.')
    for q in (3,6,7,8,9,10,11,13,16):
        exponent = comb(q-1,2)
        determinants = tuple(map(determinant,grams(q)))
        assert determinants == ((q+1)**exponent,(q-1)**(exponent+1))
        if q >= 6:
            square = all(isqrt(x)**2 == x for x in determinants)
            assert square == (obstruction(q) is None)
        print(f'{q} tables: exact determinants agree, required nonsquare = {obstruction(q)}.')
