"""Run with Python 3.10+ and NumPy. All generators are local and deterministic."""
from pathlib import Path
import csv,json
import numpy as np
from worlds import trees,index,target,pixel_views,random_views,pinholes
from infer import rank_from_views,predict,projective_matrix

SEED=20261213
HERE=Path(__file__).resolve().parent
LANDMARKS=['','L','R','LRL','RLR']
def run_tree(depth=17):
    p=trees(depth)
    X=p[:,:4]
    cal=np.array([index(w) for w in LANDMARKS])
    y0,y1=target(p),target(p,True)
    assert np.array_equal(y0[cal],y1[cal])
    # Shuffle the same way in all images so that a row is an anonymous ID,
    # not an instruction for drawing a particular branch.
    perm=np.random.default_rng(SEED).permutation(len(p))
    inv=np.argsort(perm)
    x=X[perm]
    r,s,b=rank_from_views(x)
    predictions,T=predict(x,inv[cal],y0[cal])
    pred=predictions[inv]
    mask=np.ones(len(X),bool); mask[cal]=False
    err0=np.linalg.norm(pred-y0,axis=1)[mask]
    err1=np.linalg.norm(pred-y1,axis=1)[mask]
    sixth=index('LL')
    selected=np.r_[cal,sixth]
    all5=np.column_stack([X,y1])
    original=float(np.linalg.norm(y1[sixth]-pred[sixth]))
    assert err0.max()<1e-10 and r==4
    assert rank_from_views(all5[selected])[0]==5
    out=dict(depth=depth,paired_nodes=len(X),calibration_count=len(cal),held_out=int(mask.sum()),
             lower_bound=r,conditioning=float(np.linalg.cond(np.column_stack([X[cal],np.ones(5)]))),
             four_max_error=float(err0.max()),four_rms=float(np.sqrt(np.mean(err0**2))),
             five_rms=float(np.sqrt(np.mean(err1**2))),five_max_error=float(err1.max()),
             five_misses_over_1e_8=int((err1>1e-8).sum()),LL_miss=original,
             six_matching_points_rank=rank_from_views(all5[selected])[0],
             full_three_view_ranks=[rank_from_views(np.column_stack([X,y]))[0] for y in [y0,y1]],
             quantized_ranks={str(side):[rank_from_views(pixel_views(z,side),.5)[0] for z in (X,all5)] for side in (32,64,128,256,512,1024)},
             fitted_affine=T.tolist())
    with (HERE/'landmarks.csv').open('w',newline='') as file:
        w=csv.writer(file, lineterminator='\n');w.writerow(['history','F_x','F_y','D_x','D_y','pred_x','pred_y','actual4_x','actual4_y','actual5_x','actual5_y'])
        for name,i in zip(LANDMARKS+['LL'],selected):
            w.writerow([name or 'root',*X[i],*pred[i],*y0[i],*y1[i]])
    return out

def random_test(repeats=100):
    rng=np.random.default_rng(SEED)
    rows=[]
    for d in range(2,9):
        for n in range(repeats):
            y=random_views(d,rng)
            r,s,t=rank_from_views(y,.5)
            assert r<=d
            rows.append([d,n,r,round(s[d-1],7),round(s[d],7),round(t,7)])
    with (HERE/'trials.csv').open('w',newline='') as file:
        writer=csv.writer(file, lineterminator='\n')
        writer.writerow(['latent_d','trial','estimated_min','singular_d','singular_d_plus_1','budget'])
        writer.writerows(rows)
    result={d:sum(1 for dim,n,r,*_ in rows if d==dim==r) for d in range(2,9)}
    blind=[rank_from_views(random_views(5,rng,blind=True),.5)[0] for _ in range(repeats)]
    ret=[]
    for _ in range(repeats):
        Y=pinholes(rng)
        r=rank_from_views(Y)[0]; proj=int(np.linalg.matrix_rank(projective_matrix(Y)))
        ret.append([r,proj])
    bad=random_views(3,rng,side=None,views=2)
    bad[:,2:]=bad[rng.permutation(len(bad)),2:]
    return dict(correct_by_dimension=result,correct=sum(result.values()),total=len(rows),
        rank_from_5D_when_axis_hidden={i:blind.count(i) for i in set(blind)},
        pinhole_3D_affine_rank4=sum(r==4 for r,p in ret),pinhole_trials=len(ret),
        pinhole_3D_projective_full_rank=sum(p==9 for r,p in ret),
        shuffled_3D_projective_rank=int(np.linalg.matrix_rank(projective_matrix(bad))))

if __name__=='__main__':
    result=dict(seed=SEED,tree=run_tree(),controls=random_test())
    (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
