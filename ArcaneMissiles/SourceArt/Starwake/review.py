"""Check decoded preview for motion, release, contact, and decay in each shot."""
from pathlib import Path
import subprocess as sp, json
import numpy as np
from client import PROJECT as root
folder=root/'Preview'/'Starwake'
video=folder/'Starwake.mp4'
p=sp.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate,duration','-of','json',str(video)],capture_output=True,check=True)
probe=json.loads(p.stdout)['streams'][0]
print(probe)
assert (probe['width'],probe['height'],probe['nb_frames'],probe['r_frame_rate'])==(1920,1080,'720','60/1')
raw=sp.check_output(['ffmpeg','-v','error','-i',str(video),'-vf','scale=480:270','-pix_fmt','rgb24','-f','rawvideo','-'])
arr=np.frombuffer(raw,dtype=np.uint8).reshape((3,240,270,480,3))
records=[]
for index,shot in enumerate(arr):
    r,g,b=[shot[:,:,:,i].astype(np.int16) for i in range(3)]
    magenta=((b>149)&(r>108)&(b>g+38)&(r>g+18))
    count=magenta.sum(axis=(1,2))
    frames=np.flatnonzero(count>8)
    delta=np.count_nonzero(magenta[1:]!=magenta[:-1],axis=(1,2))
    report=dict(shot=index+1,first=int(frames[0]),last=int(frames[-1]),peak=int(count.max()),stalled=(np.flatnonzero(delta[36:153]<12)+36).tolist(),residual=int(count[-15:].max()))
    if index==0:
        on_target=magenta[:,121:153,416:436].sum((1,2))
        report['target_pixels_by_wave']=[int(on_target[j:j+24].max()) for j in (74,99,124,150,175)]
    print(report)
    assert not report["stalled"]
    if index==0:assert min(report["target_pixels_by_wave"])>5
    assert report['peak']>500 and report['residual']<10
    records.append(report)
stats=json.loads((root/'Saved/Starwake/NS_Starwake.json').read_text())
assert len(stats['emitter_stats'])==11
assert not stats['has_issues'] and all(s['valid'] and s['compile_status']=='UpToDate' for e in stats['emitter_stats'] for s in e['scripts'])
out=dict(preview=probe,shots=records,emitters=[s['emitter'] for s in stats['emitter_stats']],errors=stats['error_count'],warnings=stats['warning_count'])
(folder/'Verification.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
