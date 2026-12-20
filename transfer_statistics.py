"""Frozen Hindi-English zero-shot evaluation with subgroup bootstrap uncertainty.

No target labels enter training or checkpoint selection. This measures an association,
not the causal effect of language ratio. Bootstrap intervals resample examples within
subgroups (multinomial confusion-table bootstrap, equivalent for the metric).
"""
from pathlib import Path
import gc,os
import app
import numpy as np
import pandas as pd
import torch
from engine import restore,checkpoint,forward
from data_utils import tokenize,SENT
from sklearn.metrics import confusion_matrix
ROOT=Path(__file__).resolve().parent

def macro(table):
    tp=np.diagonal(table,axis1=-2,axis2=-1)
    denom=table.sum(axis=-2)+table.sum(axis=-1)
    return np.divide(2*tp,denom,out=np.zeros_like(tp,dtype=float),where=denom!=0).mean(axis=-1)
def ci(samples):return np.quantile(samples,[.025,.975]).tolist()
def evaluate():
    os.chdir(ROOT);torch.set_num_threads(2)
    device='cuda' if torch.cuda.is_available() else 'cpu'
    frame=pd.read_csv('data/raw/hinglish.csv').fillna('').sort_values('token_count')
    assert len(frame)==3000 and set(frame.sentiment)==set(SENT)
    samples=[dict(tokens=tokenize(str(t)) or ['?']) for t in frame.text]
    hindi=frame.hin_count.to_numpy()>frame.eng_count.to_numpy()
    rng=np.random.default_rng(42);results=[];predictions=[]
    for name in ['adjusted','egypt','two_layers']:
        info=restore(checkpoint(name,'sent'),device)
        guesses=[]
        for i in range(0,len(samples),8):
            guesses.extend(SENT[k] for k in forward(info,samples[i:i+8])[1].argmax(-1).tolist())
        del info;gc.collect()
        if device=='cuda':torch.cuda.empty_cache()
        pred=np.asarray(guesses);gold=frame.sentiment.to_numpy()
        for row_id,y,yhat,h in zip(frame.index,gold,pred,hindi):predictions.append(dict(model=name,source_id=int(row_id),gold=y,prediction=yhat,subset='Hindi majority' if h else 'English or tied'))
        draws={};points={}
        for label,mask in [('all',np.ones(len(frame),dtype=bool)),('Hindi majority',hindi),('English or tied',~hindi)]:
            cm=confusion_matrix(gold[mask],pred[mask],labels=SENT)
            point=float(macro(cm));draw=macro(rng.multinomial(int(cm.sum()),cm.ravel()/cm.sum(),size=1000).reshape(-1,3,3));lo,hi=ci(draw)
            draws[label]=draw;points[label]=point
            results.append(dict(model=name,subset=label,n=int(mask.sum()),macro_f1=point,ci_low=lo,ci_high=hi,device=device))
        delta=points['English or tied']-points['Hindi majority'];lo,hi=ci(draws['English or tied']-draws['Hindi majority'])
        results.append(dict(model=name,subset='English-or-tied minus Hindi-majority',n=len(frame),macro_f1=delta,ci_low=lo,ci_high=hi,device=device))
        pd.DataFrame(predictions).to_csv('outputs/zero_shot_predictions.csv',index=False)
        pd.DataFrame(results).to_csv('outputs/zero_shot_statistics.csv',index=False)
        print(name,device,'difference',delta,'95% CI',lo,hi,flush=True)
if __name__=='__main__':evaluate()
