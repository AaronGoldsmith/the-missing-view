"""Rigorous rejection of an ideal 3D camera pair even with pixel uncertainty.

The nine indexed matches were selected for spread using pivoted QR on the
transpose of the rounded design matrix of all 262,143 points. We freeze
them here so that checking the certificate needs only the standard library.
"""
from fractions import Fraction as Q
from certify import endpoint, palindrome, repeat

# Printed coordinates use an image centered at (0,0) with +y up.
# A 1024-square coordinate chart translates both axes by 512.
DATA = {
    'LRLRLRLRLRLRLRLRL': (-93,489,-134,443),
    'RRRRLRLRLRLRLRLRL': (357,122,388,103),
    'LLLLRLRLRLRLRLRLR': (-357,122,-388,103),
    'LLLLLLLLRLRLRLRLR': (-274,-158,-266,-169),
    'RRRRRRRRLRLRLRLRL': (274,-158,266,-169),
    'RLRLRLRLRLRLRLRLR': (93,489,134,443),
    'RLLLLLLLRLRLRLRLR': (25,178,-33,122),
    'LRRRRRLRLRLRLRLR': (6,154,79,171),
    'RLLLLRLRLRLRLRLRL': (-40,174,-85,219)
}

def inverse(M):
    n=len(M)
    a=[[Q(t) for t in row]+[Q(i==j) for j in range(n)] for i,row in enumerate(M)]
    for k in range(n):
        pivot=next(i for i in range(k,n) if a[i][k])
        a[k],a[pivot]=a[pivot],a[k]
        a[k]=[t/a[k][k] for t in a[k]]
        for i in range(n):
            if i!=k:
                a[i]=[u-a[i][k]*v for u,v in zip(a[i],a[k])]
    return [row[n:] for row in a]

def bound(error):
    M=[];limits=[]
    for x,y,u,v in DATA.values():
        p=[x,y,1];q=[u,v,1];e=[error,error,0]
        M.append([a*b for a in p for b in q])
        limits.append([abs(p[i])*e[j]+abs(q[j])*e[i]+e[i]*e[j]
                       for i in range(3) for j in range(3)])
    inv=inverse(M)
    # If the exact matrix is M+E, the maximum absolute row sum of E inv(M)
    # is at most the following rational number. If less than 1, I+E inv(M)
    # has no nonzero null vector, hence M+E is invertible for EVERY allowed E.
    sums=[sum(map(abs,row)) for row in inv]
    return max(sum(a*b for a,b in zip(row,sums)) for row in limits)

if __name__=='__main__':
    for name,observed in DATA.items():
        ideal=endpoint(name,palindrome)+endpoint(name,repeat)
        assert all(x-Q(1,2)<150*v.lo<=150*v.hi<x+Q(1,2) for x,v in zip(observed,ideal))
    print('All nine rounded pairs verified by interval arithmetic.')
    for e in [Q(1,2),Q(1),Q(2),Q(3)]:
        c=bound(e)
        assert c<1
        print(f'At +/-{float(e):.1f} px per coordinate, row-sum bound = {float(c):.9f} < 1')
