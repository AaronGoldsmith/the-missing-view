"""The inference code. It sees only corresponding coordinates in anonymous rows.
No rule names, camera matrices, hidden coordinates or ground truth enter here."""
import numpy as np

def rank_from_views(views, rounding=0.):
    """A lower bound when every coordinate error is bounded by rounding.
    Return count, singular values and threshold. With rounding=0 use a floating
    point tolerance. Under real exact arithmetic, centered rank is the least
    possible ambient dimension for unrestricted affine readouts.
    """
    y=np.asarray(views,dtype=np.float64)
    s=np.linalg.svd(y-y.mean(0),compute_uv=False)
    budget=rounding*np.sqrt(y.size)+max(y.shape)*np.finfo(float).eps*s[0]
    return int(np.sum(s>budget)),s,float(budget)

def predict(views, indices, calibration):
    """Fit the held-out view using five calibration pairs only. Each row of
    views contains the 2D position in each of two other views. Return all
    predictions and the matrix, including the intercept as its last row."""
    x=np.column_stack((views,np.ones(len(views))))
    if np.linalg.matrix_rank(x[indices])!=x.shape[1]:
        raise ValueError('Calibration does not span the observed coordinates')
    B=np.linalg.lstsq(x[indices],calibration,rcond=None)[0]
    return x@B,B

def projective_matrix(points):
    """Independent linear constraint for a 3D source viewed through two
    rank-three linear cameras in homogeneous coordinates (ideal pinhole case).
    A full column rank of 9 excludes a nonzero fundamental matrix. A lower
    rank is NOT a certificate of a physical 3D reconstruction."""
    ones=np.ones(len(points))
    P=np.column_stack((points[:,:2],ones))
    Q=np.column_stack((points[:,2:],ones))
    return (P[:,:,None]*Q[:,None,:]).reshape(-1,9)


def infer_pair_effect(base, first15):
    """Second stage. Histories are now disclosed as a binary heap (root = 0)
    with the two children of row j at 2j+1 and 2j+2. We supply a hypothesis:
    edge corrections depend on the last two turns and scale geometrically
    across levels. Learn four vector offsets and their common ratio. No
    additional target coordinates are available beyond depth three.
    """
    if len(first15)!=15: raise ValueError('Need exactly the first fifteen points')
    residual=first15-base[:15]
    second=residual[3:7]-np.repeat(residual[1:3],2,axis=0)
    third=residual[7:15]-np.repeat(residual[3:7],2,axis=0)
    pattern=np.tile(second,(2,1))
    denom=(pattern**2).sum()
    if denom<1.e-20: raise ValueError('No evidence for a second-level effect')
    ratio=(pattern*third).sum()/denom
    ans=np.zeros_like(base)
    for level in range(2,len(base).bit_length()):
        sub=slice(2**level-1,2**(level+1)-1)
        parent=slice(2**(level-1)-1,2**level-1)
        ans[sub]=np.repeat(ans[parent],2,axis=0)+np.tile(second,(2**(level-2),1))*ratio**(level-2)
    return base+ans,second,float(ratio)
