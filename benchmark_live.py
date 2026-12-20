"""Compare frozen deployment models on the same 24 test inputs, CPU-only."""
from pathlib import Path
import gc,os,threading,time
os.environ["CUDA_VISIBLE_DEVICES"]="-1"
import app
import pandas as pd,psutil,torch
from dashboard import NAMES,compare,cached
from data_utils import load
ROOT=Path(__file__).resolve().parent

def benchmark():
    os.chdir(ROOT);torch.set_num_threads(2)
    records=[r for r in load("data/real.jsonl") if r.get("split")=="test" and r.get("sentiment")][:24]
    texts=[" ".join(r["tokens"][:100]) for r in records]
    assert len(texts)==24
    proc=psutil.Process();rows=[]
    for model in NAMES:
        cached.clear();gc.collect()
        baseline=proc.memory_info().rss;peak=[baseline];stop=threading.Event()
        def sample():
            while not stop.wait(.02):peak[0]=max(peak[0],proc.memory_info().rss)
        thread=threading.Thread(target=sample,daemon=True);thread.start()
        try:
            t=time.perf_counter();a=compare(model,texts);cold=time.perf_counter()-t
            t=time.perf_counter();b=compare(model,texts);warm=time.perf_counter()-t
            assert len(a)==len(b)==len(texts)
            assert [x["sentiment"] for x in a]==[x["sentiment"] for x in b]
        finally:
            peak[0]=max(peak[0],proc.memory_info().rss);stop.set();thread.join()
        rows.append(dict(model=model,device="cpu",threads=2,n_texts=len(texts),cold_seconds=cold,warm_ms_per_text=1000*warm/len(texts),baseline_rss_mb=baseline/2**20,peak_rss_mb=peak[0]/2**20,incremental_peak_mb=(peak[0]-baseline)/2**20))
        pd.DataFrame(rows).to_csv("outputs/live_benchmark.csv",index=False)
        print(model,round(cold,3),round(1000*warm/len(texts),3),round(peak[0]/2**20,1),flush=True)
        del a,b
    cached.clear()
    scores=pd.read_csv("outputs/matched_scores.csv")
    benchmark=pd.DataFrame(rows)
    selected=scores[["model","token_accuracy","token_f1","sentiment_accuracy","sentiment_f1","tokens","sentences","params"]]
    final=benchmark.merge(selected,on="model",how="left",validate="one_to_one")
    final.to_csv("outputs/final_comparison.csv",index=False)
if __name__=="__main__":benchmark()
