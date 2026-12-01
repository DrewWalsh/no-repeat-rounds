"""Search nine rounds on 26 people for symmetries of order four."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
import argparse
from time import monotonic

from check_rotations import admits_clique


CAPACITY = (2,3,3,4,4,4,4, 3,3,3,3,4,4,4)
SMALL = (0,2,9,10)
ANCHORS = (0,1,7,8)
TIES = sum(1<<i for i in (3,4,5,9,11,12))


@lru_cache(None)
def shapes(kind):
    candidates = list(combinations_with_replacement(range(7),4))
    n_double = 0 if kind=='full' else 1
    quota = 1 if kind=='special' else 2
    result = []
    for one,two in product(candidates,repeat=2):
        if len(set(one))+len(set(two)) != 8-n_double:
            continue
        cells = one + tuple(t+7 for t in two)
        counts = tuple(cells.count(i) for i in range(14))
        if sum(counts[i] for i in SMALL)!=quota or sum(counts[i] for i in ANCHORS)!=quota:
            continue
        once = sum(1<<i for i,v in enumerate(counts) if v)
        twice = sum(1<<i for i,v in enumerate(counts) if v==2)
        incr = sum(1<<i for i in range(13) if counts[i]<counts[i+1])
        untie = sum(1<<i for i in range(13) if counts[i]!=counts[i+1])
        result.append((once,twice,counts,incr,untie,(one,two)))
    return tuple(result)


def dot(a,b):
    return ((a[0]&b[0]).bit_count()+(a[1]&b[0]).bit_count()
            +(a[0]&b[1]).bit_count()+(a[1]&b[1]).bit_count())


def positions(order, start, who):
    return sum(1 << (7*(start+h)+order[(who-h)%4]) for h in range(4))


@lru_cache(16384)
def tracks(fixed, cells):
    orders = [sorted(set(permutations(seats))) for seats in cells]
    # Translate the names inside this orbit. Moving by two preserves any fixed
    # half-orbit table, while every translation preserves a single full table.
    shifts = (1,2,3) if len(set(fixed))==1 else (2,)
    orders[0] = [a for a in orders[0] if all(a <= a[h:]+a[:h] for h in shifts)]
    anchors = [1<<i | sum(1<<(7*r + (i ^ ((r-1)%2))) for r in range(1,9))
               for i in (0,1)]
    out = []
    for a,b in product(*orders):
        people = tuple((1<<fixed[k]) | positions(a,1,k) | positions(b,5,k) for k in range(4))
        if any((x&y).bit_count()!=1 for x,y in combinations(people,2)):
            continue
        if any((x&y).bit_count()!=1 for x in people for y in anchors):
            continue
        out.append(people)
    return tuple(out)


def difference_contacts(a, b, gap):
    """Meetings between member zero of one orbit and member gap of the other."""
    count = int(a[0][0] == b[0][gap])
    for one, two in zip(a[1:], b[1:]):
        for x in range(4):
            if one[x] == two[(x+gap)%4]:
                count += 1
                if count > 1:
                    return count
    return count


@lru_cache(16384)
def relative_rows(fixed, cells):
    domain = []
    rotations = (1,2,3) if len(set(fixed))==1 else (2,)
    for a,b in product(*(sorted(set(permutations(g))) for g in cells)):
        if any(a > a[j:]+a[:j] for j in rotations):
            continue
        row = (fixed,a,b)
        if any(difference_contacts(row,row,j)!=1 for j in (1,2)):
            continue
        anchor = [int(fixed[0]==0),int(fixed[0]==1)]
        for start in (a,b):
            for x,table in enumerate(start):
                if table < 2:
                    anchor[table ^ (x%2)] += 1
        if anchor==[1,1]:
            domain.append(row)
    return tuple(domain)


@lru_cache(65536)
def difference_mask(one,two):
    used = 0
    for x,table in enumerate(one):
        for y,other in enumerate(two):
            if table==other:
                bit = 1<<((y-x)%4)
                if used&bit:
                    return -1
                used |= bit
    return used


def relative_compatible(a,b):
    used = sum(1<<k for k,t in enumerate(b[0]) if a[0][0]==t)
    for one,two in zip(a[1:],b[1:]):
        bits = difference_mask(one,two)
        if bits<0 or used&bits:
            return False
        used |= bits
    return used==15


def relative_search(domains):
    if not domains:
        return True
    first,*rest = sorted(domains,key=len)
    for candidate in first:
        possible = []
        for domain in rest:
            next_rows = [row for row in domain if relative_compatible(candidate,row)]
            if not next_rows:
                break
            possible.append(next_rows)
        else:
            if relative_search(possible):
                return True
    return False


def search(whole, method, wide=False):
    fixed = [(0,1,0,1)] + [(2+i,)*4 for i in range(whole)]
    partners = {}
    for i in range(whole+2,7,2):
        a = len(fixed)
        fixed.extend([(i,i+1,i,i+1)]*2)
        partners[a] = a+1
        partners[a+1] = a
    kinds = ['special']+['full']*whole+['half']*(5-whole)
    domains = [shapes(k) for k in kinds]
    last = {row[2]:row for row in domains[-1]}
    stats = Counter()

    def scan(chosen, domains, capacity, ties):
        k = len(chosen)
        if k==5:
            candidate = last.get(capacity)
            if candidate is None or candidate[3]&ties:
                return
            if any(dot(row,candidate)!=(2 if partners.get(i)==5 else 4) for i,row in enumerate(chosen)):
                return
            layout = chosen + (candidate,)
            stats['occupancies'] += 1
            if method=='tables':
                found = admits_clique([tracks(f,row[5]) for f,row in zip(fixed,layout)])
            elif method=='differences':
                found = relative_search([relative_rows(f,row[5]) for f,row in zip(fixed,layout)])
            else:
                found = False
            if found:
                print('C4 RESOLUTION',whole,[r[5] for r in layout],flush=True)
                raise RuntimeError('A compatible set of seatings exists')
            return
        for row in domains[0]:
            if row[3]&ties:
                continue
            if not wide and k>1 and kinds[k]=='full' and chosen[-1][2]<row[2]:
                continue
            if not wide and partners.get(k)==k-1 and chosen[-1][2]<row[2]:
                continue
            residual = tuple(a-b for a,b in zip(capacity,row[2]))
            if min(residual)<0 or max(residual)>2*(5-k):
                continue
            allowed = []
            for j, domain in enumerate(domains[1:], k+1):
                target = 2 if partners.get(k)==j else 4
                options = [other for other in domain if dot(row,other)==target]
                if not options:
                    break
                allowed.append(options)
            else:
                scan(chosen+(row,),allowed,residual,ties & ~row[4])
    scan((),domains[:-1],CAPACITY,TIES)
    return stats


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--whole',type=int,choices=(1,3,5))
    p.add_argument('--method',choices=('tables','differences','occupancies'),default='tables')
    p.add_argument('--wide',action='store_true',help='do not sort interchangeable participant orbits')
    args = p.parse_args()
    for j in (1,3,5):
        if args.whole is None or j==args.whole:
            start = monotonic()
            print(j,search(j,args.method,args.wide),f'{monotonic()-start:.1f}s',flush=True)
