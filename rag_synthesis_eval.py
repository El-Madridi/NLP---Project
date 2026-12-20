"""Measure actual Qwen composition on frozen additional questions, never claim fallback is generation."""
from pathlib import Path
import os
import time
import app  # registers the notebook modules
import pandas as pd
import torch
import rag
from grounding import supported

ROOT = Path(__file__).resolve().parent

def evaluate():
    torch.set_num_threads(2)
    cases=pd.read_csv(ROOT/'outputs/guide_holdout.csv').fillna('')
    rows=[]
    for row in cases.itertuples():
        t=time.monotonic()
        response,hits,status=rag.answer(row.question,compose=True)
        retrieved=[e['title'] for e,_ in hits]
        refs=[p for e,_ in hits for p in (e['ar'],e['en'])]
        answerable=bool(row.expected)
        grounded=bool(supported(response,refs)) if hits else not answerable
        expected_found=row.expected in retrieved if answerable else not hits
        # Strict evidence coverage: compare to the saved reference passage(s), not subjective answer quality.
        sentences=lambda text: {s.strip() for s in rag.re.split(r'(?<=\.)\s+|\n+',text) if s.strip()}
        coverage=sentences(row.answer).issubset(sentences(response)) if answerable else not hits
        rows.append(dict(device=os.environ.get("CODESWITCH_RAG_DEVICE","cpu"),question=row.question,answerable=answerable,status=status,generated=status=='Qwen verified synthesis',fallback='fallback' in status.lower(),expected_retrieved=expected_found,grounded=grounded,reference_coverage=coverage,seconds=time.monotonic()-t,answer=response))
        print(f'{len(rows)}/{len(cases)}: {status}',flush=True)
        pd.DataFrame(rows).to_csv(ROOT/'outputs/qwen_composition_eval.csv',index=False)
    frame=pd.DataFrame(rows)
    print(frame[['generated','fallback','expected_retrieved','grounded','reference_coverage']].mean().to_string())

if __name__=='__main__':
    import os
    os.chdir(ROOT)
    evaluate()
