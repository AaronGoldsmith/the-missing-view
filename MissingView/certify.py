"""Certify the affine and projective obstructions by rational interval arithmetic.
The complete calculation uses only the Python standard library."""
from functools import lru_cache
from fractions import Fraction as Q
from math import comb, isqrt
from itertools import product


class Bounds:
    def __init__(self, lo, hi=None):
        self.lo = Q(lo)
        self.hi = self.lo if hi is None else Q(hi)
        assert self.hi >= self.lo

    def __add__(self, b):
        return Bounds(self.lo + b.lo, self.hi + b.hi)

    def __sub__(self, b):
        return Bounds(self.lo - b.hi, self.hi - b.lo)

    def __mul__(self, b):
        v = [x*y for x in (self.lo,self.hi) for y in (b.lo,b.hi)]
        return Bounds(min(v), max(v))

    def __str__(self):
        return f"about {float(self.lo):+.12f} (bound width {float(self.hi-self.lo):.2g})"


def root(q):
    """Exact enclosure of sqrt(q) with width 10^(-24)."""
    den = 10**24
    a = isqrt(q.numerator * den**2 // q.denominator)
    return Bounds(Q(a,den), Q(a+1,den))


def palindrome(w):
    return max(len(w)-i for i in range(len(w)) if w[i:]==w[i:][::-1])


def repeat(w):
    return 1 + max([0]+[len(w)-i for i in range(1,len(w)) if w[i:] in w[:-1]])


def endpoint(word, score):
    """First Turn and Déjà Vu use precisely the same tangent-arc geometry.

    At each fork, the new heading is a rotation of the old heading.
    Its cosine is sqrt(a/(a+b)) and its signed sine is ±sqrt(b/(a+b)).
    """
    x, y = Bounds(0), Bounds(0)
    u, v = Bounds(0), Bounds(1)
    mass = Q(1)
    for i,c in enumerate(word):
        sign = Bounds(1 if c=='L' else -1)
        a = score(word[:i+1])
        b = score(word[:i]+('R' if c=='L' else 'L'))
        co, si = root(Q(a,a+b)), sign * root(Q(b,a+b))
        radius = root(mass * Q(a,b))
        U, V = co*u-si*v, si*u+co*v
        x, y = x+sign*radius*(V-v), y+sign*radius*(u-U)
        u, v = U, V
        mass *= Q(a,a+b)
    return x,y


def det(rows):
    """Cofactor expansion, with cached subdeterminants."""
    @lru_cache(None)
    def sub(cols):
        if not cols:
            return Bounds(1)
        result=Bounds(0)
        i=len(rows)-len(cols)
        for j,col in enumerate(cols):
            item=rows[i][col]*sub(cols[:j]+cols[j+1:])
            result=result-item if j%2 else result+item
        return result
    return sub(tuple(range(len(rows))))


def certify():
    pairs=lambda w: endpoint(w,palindrome)+endpoint(w,repeat)
    four=[pairs(w) for w in ('L','R','LRL','RLR')]
    d=det(four)
    assert d.hi<0
    print('Four-coordinate determinant',d)
    # The LL point has z=1. The four rows above and the root have z=0.
    # For the five-coordinate minor the last column is (0,0,0,0,1).
    five=[x+(Bounds(0),) for x in four]+[pairs('LL')+(Bounds(1),)]
    z=det(five)
    assert z.hi<0
    print('Five-coordinate determinant',z)
    # For ANY two ideal 3D projective cameras, some nonzero F satisfies
    # [x y 1] F [u v 1]^T = 0 for all matched pairs in the two images.
    # The nine equations below have no nonzero simultaneous solution.
    names=('','R','LLL','LLR','RRL','RRR','LRR','RLL','RLR')
    A=[]
    for w in names:
        x,y,u,v=pairs(w)
        A.append([a*b for a in (x,y,Bounds(1)) for b in (u,v,Bounds(1))])
    e=det(A)
    print('Nine-pair determinant',e)
    assert e.lo>0 or e.hi<0
    assert Q(3184,10**9)<min(abs(e.lo),abs(e.hi))<max(abs(e.lo),abs(e.hi))<Q(3185,10**9)
    print('All three signs are certified.')
if __name__=='__main__':
    certify()
