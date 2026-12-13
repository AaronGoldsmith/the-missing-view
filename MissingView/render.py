"""Optional still renderer. Compile stroke.cpp first, as shown in README.md."""
import argparse
import ctypes as c
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np
from worlds import grow, pal, familiar, hidden_matrix
lib=c.CDLL(str(Path(__file__).with_name("stroke.so").resolve()))
lib.stroke.argtypes=[c.c_void_p,c.c_int,c.c_int,c.c_void_p,c.c_int]+[c.c_double]*7
lib.stroke.restype=None

def colors(n,key,score,pal):
    palettes=[
    [[3.,1.8,.76],[2.6,.97,.24],[1.6,.35,.18],[.53,.20,.3],[.02,.93,.84],[.025,.45,.8],[.135,.10,.38]],
    [[2.2,1.5,.72],[1.9,.9,.32],[1.2,.54,.17],[.7,.52,.33],[.11,.72,.69],[.12,.40,.62],[.17,.2,.4]],
    [[.16,1.1,1.4],[.16,.78,.86],[.1,.53,.75],[.17,.15,.55],[.67,.16,.4],[1.2,.49,.18],[1.5,.9,.4]]]
    knots=[0,4,6,8,11,15,22]
    u=key*.90+n*.10
    return np.stack([np.interp(u,knots,p)for p in np.array(palettes[pal]).T],axis=1)

def grade(im,glow=1,ss=1):
    h,w,_=im.shape
    lookup=np.clip(im*74,0,255).astype('uint8')
    base=Image.fromarray(lookup)
    for fac,rad,f in [(4,w/175,0.85),(8,w/43,.72),(16,w/11,.45)]:
        b=base.resize((w//fac,h//fac),Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(rad/fac))
        im+=np.asarray(b.resize((w,h),Image.Resampling.BILINEAR),np.float32)*(glow*f/74)
    im*= -1
    np.exp(im,out=im)
    im[:]=1.-im
    im **=.77
    im*=np.array([250,247,240],np.float32)
    im+=np.array([5,8,15],np.float32)
    pic=Image.fromarray(np.clip(im,0,255).astype('uint8'))
    return pic if ss==1 else pic.resize((w//ss,h//ss),Image.Resampling.LANCZOS)

def curves(depth=17):
    data=[];z=np.zeros(1)
    for f,d in zip(grow(depth,pal),grow(depth,familiar)):
        n=f[0]; m=np.sqrt(f[-1]*d[-1])
        MA=(m.reshape((-1,2)).sum(1)).repeat(2)
        color=colors(n,-np.log2(m),None,0)
        bits=np.arange(len(m))
        Z0=z.repeat(2)
        dz=np.isin(bits&3,[0,3])*.72**(n-2) if n>=2 else np.zeros(len(m))
        z=Z0+dz
        S=np.maximum(np.maximum(f[3]*f[4]**2,d[3]*d[4]**2),dz*.6)
        level=np.maximum(1,np.ceil(np.sqrt(S*1080))).astype(int)
        for k in np.unique(level):
            mask=level==k
            u=np.linspace(0,1,k+1)
            def trace(g):
                t,x,r,da=[g[i][mask,None] for i in (1,2,3,4)]
                val=t+x*1j*np.sign(da)*r*(1-np.exp(1j*da*u))
                assert np.max(abs(val[:,-1]-g[-2][mask]))<1.e-10
                return val[:,:-1].ravel(),np.diff(val).ravel()
            a,da=trace(f);b,db=trace(d)
            q=Z0[mask,None]+dz[mask,None]*u*u*(3-2*u)
            sw=(MA[mask,None]**.36*(1-u[1:])+m[mask,None]**.36*u[1:]).ravel()*.008+.000083
            data.append(np.column_stack([a.real,a.imag,b.real,b.imag,q[:,:-1].ravel(),da.real,da.imag,db.real,db.imag,np.diff(q).ravel(),sw,color[mask].repeat(k,axis=0),np.full_like(sw,n)]))
    return np.ascontiguousarray(np.vstack(data))
def project(v,M):
    x0=v[:,:4]@M[:4];dx=v[:,5:9]@M[:4]
    return np.ascontiguousarray(np.column_stack([x0,v[:,4],v[:,4]*0,dx,v[:,9],v[:,9]*0,v[:,10:14]]))
def range_of(r,delta):
    mat=r[:,:2]+r[:,2:4]*delta
    bl,tr=mat.min(0),mat.max(0)
    return (*((bl+tr)/2),*list(tr-bl))
def draw(r,delta,wi=850,hi=None,center=None,span=None,amp=1.55,glow=.235,ls=1.16):
    if hi is None:hi=wi
    if center is None or span is None:
        x,y,w,h=range_of(r,delta)
        if center is None:center=(x,y)
        if span is None:span=max(w,h*wi/hi)*1.13
    sc=wi/span
    im=np.zeros((hi,wi,3),'f')
    l=sc*(span/5.8)**.89
    assert r.dtype == np.float64 and r.flags.c_contiguous and r.shape[1] == 12
    lib.stroke(im.ctypes.data,wi,hi,r.ctypes.data,len(r),1.,delta,sc,wi*.5-center[0]*sc,hi*.5+center[1]*sc,l*ls,amp*(span/5.8)**.12)
    return grade(im,glow)

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description="Draw the two alternative views, with optional camera settings.")
    parser.add_argument("--x", type=float, default=118., help="x mixing angle in degrees")
    parser.add_argument("--y", type=float, default=121., help="y mixing angle in degrees")
    parser.add_argument("--shift", type=float, default=-.32, help="vertical shift per unit of z")
    parser.add_argument("--depth", type=int, choices=range(3,19), default=17)
    args=parser.parse_args()
    matrix=hidden_matrix(args.x,args.y)
    r=project(curves(args.depth),matrix)
    # The renderer rotates the extra coordinate onto the y axis, then
    # recenters and rescales each frame. Translation drops out.
    r[:,[2,3]]=r[:,[3,2]]
    r[:,[6,7]]=r[:,[7,6]]
    for delta,name in [(0.,'four'),(args.shift,'five')]:
        image=draw(r,delta,2200,2200,amp=1.75,ls=1.08)
        image.save(name+'.png')
        print('Wrote',name+'.png')
