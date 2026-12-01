"""Small finite fields encoded by base-p polynomial coefficients."""

from functools import lru_cache
from itertools import product
from math import isqrt


@lru_cache(maxsize=None)
def field(q):
    if q < 2:
        raise ValueError('the field order must be a prime power')
    p = next((d for d in range(2,isqrt(q)+1) if q%d == 0),q)
    degree,n = 0,q
    while n%p == 0:
        n //= p
        degree += 1
    if n != 1:
        raise ValueError('the field order must be a prime power')
    if degree == 1:
        return (lambda a,b:(a-b)%p), (lambda a,b:(a*b)%p)

    def remainder(poly, divisor):
        digits = list(poly)
        for k in range(len(digits)-1,len(divisor)-2,-1):
            lead = digits[k]
            for j,c in enumerate(divisor):
                place = k+1-len(divisor)+j
                digits[place] = (digits[place]-lead*c)%p
        return digits[:len(divisor)-1]

    divisors = [tuple(coeff)+(1,) for d in range(1,degree//2+1)
                for coeff in product(range(p),repeat=d)]
    monic = (coeff+(1,) for coeff in product(range(p),repeat=degree) if coeff[0])
    modulus = next(poly for poly in monic if all(any(remainder(poly,d)) for d in divisors))
    digits = [tuple((a//p**i)%p for i in range(degree)) for a in range(q)]
    def encode(poly):
        return sum(c*p**i for i,c in enumerate(poly))
    def subtract(a,b):
        return encode([(x-y)%p for x,y in zip(digits[a],digits[b])])
    @lru_cache(maxsize=None)
    def multiply(a,b):
        raw = [0]*(2*degree-1)
        for i,x in enumerate(digits[a]):
            for j,y in enumerate(digits[b]):
                raw[i+j] += x*y
        return encode([x%p for x in remainder(raw,modulus)])
    return subtract,multiply
