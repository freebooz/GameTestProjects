"""Summarise UE CSV Profiler files, including categories first seen mid-capture."""
import csv,json,sys,statistics as st
from pathlib import Path
def summary(p):
    with p.open(encoding="utf-8-sig",errors="replace",newline="") as f:
        rows=list(csv.reader(f))
    hdr=max([r for r in rows if r and r[0]=='EVENTS'],key=len)
    fi=hdr.index('FrameTime')
    rows=[r for r in rows if len(r)>fi and r[0]!='EVENTS' and r[fi].replace('.','',1).isdigit()]
    def stat(i):
        a=sorted(float(row[i] or 0) if len(row)>i else 0 for row in rows)
        return [round(v,4) for v in (st.median(a),a[int(.95*len(a))],max(a))]
    results={k:stat(i) for i,k in enumerate(hdr) if k in ['FrameTime','GameThreadTime','RenderThreadTime','GPUTime','PhysicalUsedMB','Exclusive/GameThread/Effects','Exclusive/RenderThread/RenderLighting','Exclusive/RenderThread/RenderTranslucency','Ticks/NiagaraComponent','DrawCalls','PrimitiveCount'] or any(x in k.lower() for x in ('translucency','niagara','lightgrid','particles','gpulights'))}
    return dict(count=len(rows),seconds=round(sum(float(r[fi]) for r in rows)/1000,3),metrics=results)
if __name__=='__main__':
    for t in sys.argv[1:]:
        p=Path(t)
        d=summary(p)
        p.with_suffix('.json').write_text(json.dumps(d,indent=2))
        print(p.name,d)
