"""Synthetic data generators. The extra coordinate is a deliberate stress test."""
import numpy as np
def pal(bits,n):
    score=np.ones(len(bits),np.int32)
    rev=np.zeros(len(bits),np.int64)
    for k in range(1,n+1):
        rev=2*rev+((bits>>(k-1))&1)
        score[(bits&((1<<k)-1))==rev]=k
    return score

def familiar(bits,n):
    score=np.ones(len(bits),np.int32)
    for shift in range(1,n):
        diff=bits^(bits>>shift)
        first=(diff&(-diff)) | (1<<(n-shift))
        match=np.log2(first & -first).astype(np.int32)
        np.maximum(score,match+1,out=score)
    return score

def grow(depth,rule):
    """Our original planar arc geometry. Headings are complex unit vectors."""
    pos=np.array([0j]);v=np.array([1j]);mass=np.array([1.])
    for n in range(1,depth+1):
        bits=np.arange(1<<n)
        s=rule(bits,n)
        other=s[bits^1]
        p=s/(s+other)
        sign=1-2*(bits&1)
        start=pos.repeat(2);u=v.repeat(2)
        R=np.sqrt(mass.repeat(2)*s/other)
        angle=sign*np.arccos(np.sqrt(p))
        mass=mass.repeat(2)*p
        v=u*np.exp(1j*angle)
        pos=start+1j*sign*R*(u-v)
        yield n,start,u,R,angle,pos,mass

def trees(depth):
    """Rows ordered as in a binary heap, starting with the root.
    Each history h gets the two First Turn and two Deja Vu coordinates.
    The stress test adds z. Its value is fixed before fitting any predictions.
    """
    out=[np.zeros((1,5))]
    z=np.zeros(1)
    for f,d in zip(grow(depth,pal),grow(depth,familiar)):
        n=f[0]
        bits=np.arange(1<<n)
        z=z.repeat(2)
        if n>=2:
            z+=np.isin(bits&3,[0,3])*0.72**(n-2)
        a,b=f[5],d[5]
        out.append(np.column_stack((a.real,a.imag,b.real,b.imag,z)))
    return np.vstack(out)

def index(word):
    return int('1'+word.translate(str.maketrans('LR','01')),2)-1

def hidden_matrix(xangle=118.,yangle=121.,shift=-.32):
    """A fixed affine view. Two different mixing angles and a translation."""
    u,v=np.radians([xangle,yangle])
    return np.array([[np.cos(u),0],[0,np.cos(v)],[np.sin(u),0],[0,np.sin(v)],[0,shift],[.22,-.13]])

def target(points,extra=False):
    T=hidden_matrix()
    return points[:,:4]@T[:4]+T[5]+(points[:,4:5]*T[4] if extra else 0.)

def pixel_views(X,side):
    """Fit each 2D view inside 90% of a square of the stated width and round."""
    x=X.reshape(len(X),-1,2)
    z=x-(x.max(axis=0)+x.min(axis=0))/2
    return np.rint((side-1)*(.5+.90*z/np.ptp(x,axis=0).max(1)[:,None])).reshape(len(X),-1)

def random_views(d,rng,side=1024,blind=False,views=5,n=512):
    """d independent Gaussian coordinates per point, followed by random
    orthographic cameras and an isotropic reframe in each image."""
    P=rng.normal(size=(n,d))
    if blind:P=P[:,:-1]
    A=np.column_stack([np.linalg.qr(rng.normal(size=(P.shape[1],2)))[0] for _ in range(views)])
    X=P@A
    return pixel_views(X,side) if side is not None else X

def pinholes(rng,n=512):
    """One rigid scene, two perspective views. Depth is positive for all points."""
    p=rng.uniform(-1,1,size=(n,3))
    v=.6;c=np.cos(v);s=np.sin(v)
    q=p@np.array([[c,0,-s],[0,1,0],[s,0,c]])+[.6,0,0]
    return np.column_stack([a[:,:2]/(a[:,2:3]+4) for a in (p,q)])
