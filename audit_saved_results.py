"""Recompute reported matched metrics independently from stored predictions (no model inference)."""
from pathlib import Path
import csv,json,math
from collections import Counter
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs'

def read_csv(name):
    with (OUT/name).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def score(gold,pred,labels):
    if len(gold)!=len(pred) or not gold: raise ValueError('Mismatched gold/prediction coverage')
    conf=Counter(zip(gold,pred))
    f=[]
    for c in labels:
        tp=conf[c,c]; fp=sum(n for (a,b),n in conf.items() if b==c and a!=c); fn=sum(n for (a,b),n in conf.items() if a==c and b!=c)
        f.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)
    return sum(f)/len(labels),sum(a==b for a,b in zip(gold,pred))/len(gold)
def compare(actual,reported,model,metric):
    if not math.isclose(actual,float(reported),rel_tol=1e-10,abs_tol=1e-10):
        raise AssertionError(f'{model} {metric}: recomputed={actual} reported={reported}')
def audit():
    corpus=[json.loads(x) for x in (ROOT/'data/real.jsonl').read_text(encoding='utf8').splitlines()]
    positions=[(int(r['real_row_zero_based']),int(r['word_zero_based'])) for r in read_csv('matched_positions.csv')]
    assert len(positions)==len(set(positions))==4164
    assert all(corpus[i]['split']=='test' and corpus[i].get('tags') for i,k in positions)
    sentiment={str(i):r['sentiment'] for i,r in enumerate(corpus) if r['split']=='test' and r.get('sentiment')}
    assert len(sentiment)==1829
    tag_gold=[corpus[i]['tags'][k] for i,k in positions]
    train={w.casefold() for r in corpus if r['split']=='train' and r.get('tags') for w in r['tokens']}
    seen=[corpus[i]['tokens'][k].casefold() in train for i,k in positions]
    rows=[]
    for reported in read_csv('matched_scores.csv'):
        m=reported['model']; pred=json.loads((OUT/'matched'/m/'predictions.json').read_text(encoding='utf8'))
        row={'model':m,'token_count':0,'sentence_count':0,'token_f1':'','token_accuracy':'','sentiment_f1':'','sentiment_accuracy':'','status':'verified'}
        if reported['token_f1']:
            tags=[pred[str(i)]['tags'][str(k)] for i,k in positions]
            f,a=score(tag_gold,tags,['AR','EN','OTHER'])
            for metric,value in [('token_f1',f),('token_accuracy',a)]: compare(value,reported[metric],m,metric);row[metric]=value
            assert int(float(reported['tokens']))==len(tags)
            for metric,wanted in [('seen_acc',True),('unseen_acc',False)]:
                pair=[(x,y) for x,y,z in zip(tag_gold,tags,seen) if z==wanted];compare(sum(x==y for x,y in pair)/len(pair),reported[metric],m,metric)
            row['token_count']=len(tags)
        if reported['sentiment_f1']:
            sent=[pred[i]['sentiment'] for i in sentiment]
            f,a=score(list(sentiment.values()),sent,['positive','negative','neutral'])
            for metric,value in [('sentiment_f1',f),('sentiment_accuracy',a)]: compare(value,reported[metric],m,metric);row[metric]=value
            assert int(float(reported['sentences']))==len(sent); row['sentence_count']=len(sent)
        rows.append(row)
    assert len(rows)==43
    with (OUT/'audit_saved_results.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    for name,w in [('half',0.5),('double',2.0)]:
        for row in read_csv(f'suite/{name}/joint_objectives.csv'):
            assert float(row['sent_weight'])==w
            assert math.isclose(float(row['token_ce'])+float(row['sentiment_ce']),float(row['unweighted_ce']),abs_tol=1e-6)
            assert float(row['mean_batch_objective'])>0
    print(f'Verified all {len(rows)} saved configurations on matching test IDs, including accuracy, macro-F1, seen/unseen accuracy and task-weight logs.')
    return rows
if __name__=='__main__':audit()
