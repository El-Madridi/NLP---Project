"""Build a private offline submission from verified project files; exclude caches and human label files."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs'/'CodeSwitch-submission.zip'

def include(path):
    rel=path.relative_to(ROOT)
    if any(p.startswith('.') or p in {'__pycache__','verified_chunks','setup_logs','check'} for p in rel.parts): return False
    if path.suffix.lower() in {'.zip','.part','.verified-part','.tmp','.log','.pyc','.whl'}: return False
    if path.name.startswith(('labels_','AI_DRAFT')) or path.name=='REPORT.md': return False
    if rel.parts[:2] == ('outputs','team'): return False
    return path.is_file()

def package():
    sources=json.loads((ROOT/"data/manifests/sources.json").read_text())
    for name,record in sources.items():
        if hashlib.sha256((ROOT/"data/raw"/name).read_bytes()).hexdigest()!=record["sha256"]:
            raise ValueError(f"Source hash mismatch: {name}")
    weights=json.loads((ROOT/'data/manifests/weights.json').read_text())
    for name,sha in weights.items():
        p=ROOT/name
        with p.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=sha: raise ValueError(f'Model hash mismatch: {name}')
    paths=[ROOT/p for p in ['.gitattributes','.gitignore','app.py','README.md','requirements.txt','requirements-test.txt','rag_synthesis_eval.py','audit_saved_results.py','transfer_statistics.py','benchmark_live.py','package_submission.py','verify_archive.py']]
    paths.extend(p for d in ['notebooks','data','outputs','pretrained'] for p in (ROOT/d).rglob('*') if include(p))
    paths=sorted(set(paths))
    with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
        for p in paths: z.write(p,p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(OUT) as z:
        if z.testzip() is not None: raise ValueError('ZIP CRC failed')
        for name in weights: assert name in z.namelist(),name
        assert 'notebooks/00_Main.ipynb' in z.namelist()
        print('Verified entries:',len(z.namelist()),'Size:',OUT.stat().st_size,flush=True)
    return OUT

if __name__=='__main__': print(package())
