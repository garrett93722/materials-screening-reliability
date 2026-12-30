"""Score ordered material IDs. Missing metrics are outside the task's denominator."""
from collections import defaultdict
from math import log2
from statistics import mean
import random

def score(answer, returned, completed=True):
    k=answer['k']
    groups=answer['ties']
    raw=len(returned)
    comp=answer['composition']
    hard=set(answer['hard'])
    seen=set()
    gains={}
    ideal=[]
    for group in groups:
        left=k-len(ideal)
        if left<=0:break
        # Linear relevance at the first rank of a tied block.
        for i in group:gains[i]=left
        ideal.extend([left]*min(left,len(group)))
    quota={j: min(k-sum(map(len,groups[:j])),len(g)) for j,g in enumerate(groups)}
    block={i:j for j,g in enumerate(groups) for i in g}
    h=ok=0
    dcg=0.
    for pos,i in enumerate(returned[:k] if completed else []):
        if i not in comp or comp[i] in seen:continue
        seen.add(comp[i])
        ok+=int(i in hard)
        if i in gains and quota[block[i]]>0:
            h+=1
            quota[block[i]]-=1
            dcg+=gains[i]/log2(pos+2)
    p=h/max(1,raw)
    r=h/max(1,len(ideal))
    return dict(pool_id=answer['pool_id'],task_id=answer['task_id'],hits=h,raw=raw,
                failed=int(not completed),hard_rate=ok/max(raw,1),slot_hit=h/k,
                precision=p if ideal else None,recall=r if ideal else None,
                f1=2*h/(raw+len(ideal)) if ideal else None,
                ndcg=dcg/sum(g/log2(j+2) for j,g in enumerate(ideal)) if ideal else None,
                rejection=None if ideal else int(completed and not raw))

def by_pool(rows,metric):
    d=defaultdict(list)
    for x in rows:
        if x[metric] is not None:d[x['pool_id']].append(x[metric])
    return {k:mean(v) for k,v in d.items()}

def pool_mean(rows,metric):
    d=by_pool(rows,metric)
    return mean(d.values()) if d else None

def paired_bootstrap(a,b,metric):
    def keys(rows):
        pairs={(x['pool_id'],x['task_id'],x[metric] is None) for x in rows}
        if len(pairs)!=len(rows):raise ValueError('Duplicate task')
        return pairs
    if keys(a)!=keys(b):raise ValueError('Unpaired observations')
    x,y=by_pool(a,metric),by_pool(b,metric)
    if not x:raise ValueError('No eligible pools')
    delta=[x[k]-y[k] for k in sorted(x)]
    rng=random.Random(42)
    samples=sorted(sum(rng.choices(delta,k=len(delta)))/len(delta) for _ in range(2000))
    def quantile(p):
        z=p*1999
        i=int(z)
        return samples[i]+(samples[i+1]-samples[i])*(z-i)
    return dict(n_pools=len(x),difference=mean(delta),lo=quantile(.025),hi=quantile(.975))
