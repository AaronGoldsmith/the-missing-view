"""Second experiment. The model class includes geometric decay; individual
effects and the common decay factor are unknown. The target camera is
sampled only to depth three (15 points) until evaluation."""
from worlds import trees,target,pixel_views,index
from infer import predict,infer_pair_effect
from pathlib import Path
import json
import numpy as np

def run():
    p=trees(17)
    visible=p[:,:4]
    anchors=np.array([index(w) for w in ('','L','R','LRL','RLR')])
    calibration=target(p[:15],True)
    predicted,_=predict(visible,anchors,calibration[anchors])
    corrected,effects,ratio=infer_pair_effect(predicted,calibration)
    truth=target(p,True)
    def error(v):
        L=np.linalg.norm((truth-v)[15:],axis=1)
        return dict(max=float(L.max()),rms=float(np.sqrt(np.mean(L*L))),count=len(L))
    result=dict(pair_effects=dict(zip(['LL','LR','RL','RR'],effects.round(12).tolist())),ratio=ratio,
        original=error(predicted),adapted=error(corrected))
    assert result['adapted']['max']<1e-9
    # A separate rounded-coordinate condition. 1 image unit = 150 pixels,
    # origin at (512,512). Test and training use the same fixed conversion.
    # The baseline receives its five quantized anchors. Only stage two sees
    # the other ten training points in the corrected model. For comparison,
    # best15 below refits an ordinary affine model using all 15 training points.
    def quant(x):return np.rint(512+150*x)
    x=quant(visible)
    y=quant(calibration)
    base,_=predict(x,anchors,y[anchors])
    changed,e,t=infer_pair_effect(base,y)
    targetpx=quant(truth)
    best15,_=predict(x,np.arange(15),y)
    def rms_pixels(guess):
        return float(np.sqrt(np.mean(np.sum((guess[15:]-targetpx[15:])**2,axis=1))))
    result["integer_pixels"]=dict(base_rms=rms_pixels(base),affine15_rms=rms_pixels(best15),corrected_rms=rms_pixels(changed),fitted_factor=t)
    return result

if __name__=='__main__':
    msg=json.dumps(run(),indent=2)
    print(msg)
    Path(__file__).with_name('forecast.json').write_text(msg+'\n')
