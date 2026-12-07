"""Screen-space regression checks for the runtime hook at 1280x720."""
from pathlib import Path
import numpy as np
import json, subprocess as sp
root=Path(__file__).resolve().parents[2]/'Preview'/'Starwake'
def energy(k):
    data=sp.check_output(['ffmpeg','-v','error','-i',str(root/'Live'/(k+'.png')),'-pix_fmt','rgb24','-f','rawvideo','-'])
    r,g,b=np.frombuffer(data,dtype=np.uint8).reshape(720,1280,3)[:,246:1080,:].astype(np.int16).transpose(2,0,1)
    return int(((b>149)&(r>108)&(b>g+38)&(r>g+18)).sum())
active='Flight Lite Redirect ChannelClosed Concurrent Bright Restart'.split()
idle='Fade Idle AfterChannel Cancelled HardStop Cleanup'.split()
if __name__=='__main__':
    bad=[]
    counts={}
    for k in active+idle:
        count=energy(k)
        counts[k]=count
        if (k in active and count<2000) or (k in idle and count>150):bad.append(k)
        print(k,count,flush=True)
    assert not bad,bad
    assert json.loads((root/'Runtime.json').read_text())['marks'][-1][1]=='PASS'
    (root/'ScreenChecks.json').write_text(json.dumps(counts,indent=2))
