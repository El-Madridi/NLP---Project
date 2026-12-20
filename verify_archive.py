"""Extract own submission ZIP in a new working directory and run offline readiness gates."""
from pathlib import Path
import argparse,os,sys,subprocess,tempfile,zipfile
ROOT=Path(__file__).resolve().parent

def verify(archive):
    destination=Path(tempfile.mkdtemp(prefix='codeswitch_offline_',dir=ROOT.parent))
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        if any(Path(n).is_absolute() or '..' in Path(n).parts for n in names): raise ValueError('Invalid archive member')
        z.extractall(destination)
    env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',PYTHONUTF8='1',MPLBACKEND='Agg',OMP_NUM_THREADS='2',TOKENIZERS_PARALLELISM='false',MPLCONFIGDIR=str(destination/'_matplotlib'),CODESWITCH_RAG_DEVICE='cpu')
    prepared=destination/'data/real.jsonl'
    original=prepared.read_bytes()
    for args in [['app.py','--check'],['audit_saved_results.py'],['app.py','--run','sources'],['app.py','--run','prepare_data'],['app.py','--run','final_checks'],['app.py','--run','final_checks','--labs'],['app.py','--run','reproduce'],['app.py','--run','test_release','--models']]:
        print('Offline:',*args,flush=True)
        subprocess.run([sys.executable,'-B',*args],cwd=destination,env=env,check=True)
        if args[-1]=='prepare_data' and prepared.read_bytes()!=original:
            raise AssertionError('Rebuilt primary dataset differs from the archived dataset')
    print("Offline: real assistant retrieval and grounding",flush=True)
    smoke = """import app,rag,torch; from grounding import supported
torch.set_num_threads(2)
question="Which datasets are used?"
for method in ("tfidf","semantic","hybrid"):
    hits=rag.search("How do I launch the app?" if method=="semantic" else question,method)
    assert hits,method
    assert hits[0][0]["title"].startswith("Run the app" if method=="semantic" else "Sources"), (method,hits[0][0]["title"])
    print(method,hits[0][0]["title"],flush=True)
text,hits,status=rag.answer(question,method="hybrid")
assert hits and supported(text,[e["en"] for e,_ in hits]),status
text,hits,status=rag.answer("Who won the world cup?",method="hybrid")
assert not hits and status=="No match"
print("Offline real RAG passed",flush=True)
"""
    subprocess.run([sys.executable,"-B","-c",smoke],cwd=destination,env=env,check=True)
    print('Offline acceptance passed:',destination,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--archive',type=Path,default=ROOT/'outputs/CodeSwitch-submission.zip');args=parser.parse_args();verify(args.archive)
