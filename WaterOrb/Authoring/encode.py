"""Verify a complete standalone capture and export a five-second real-time study."""
import json
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys

from PIL import Image
from motion import layers

root = Path(__file__).resolve().parents[1]
saved = root / 'Saved'
preview = root / 'Preview'
raw = saved / 'Screenshots/WindowsEditor'

def frame(i):
    return raw / f'MovieFrame{i:05d}.png'

def brightness(index):
    with Image.open(frame(index)) as im:
        assert im.size == (1080,1080)
        blue=im.getchannel('B')
        return sum(blue.crop((405,237,675,498)).histogram()[208:])

def encode(tag, chart=False):
    diag = json.loads((saved/'WaterOrb.json').read_text(encoding='utf8'))
    assert not diag['errors'] and not diag['warnings']
    assert {e['emitter'] for e in diag['emitter_stats']} == {l[0] for l in layers}
    assert all(s['valid'] for e in diag['emitter_stats'] for s in e['scripts'])
    log = (saved / (tag+'.log')).read_text(encoding='utf8', errors='replace')
    level='L_WaterOrb' if chart else 'L_BlueHour'
    assert 'LoadMap: /Game/WaterOrb/Demo/'+level in log and 'LogExit: Exiting.' in log
    assert not re.search(r'Failed to compile Material|LogNiagara\w*: Error|LogLoad: Error|Fatal error:|Failed to load /Game/WaterOrb',log)
    ids = list(map(int, re.findall(r'Tracing Screenshot "MovieFrame(\d+)" taken with size: 1080 x 1080',log)))
    assert len(ids)>=305 and ids == list(range(ids[0],ids[0]+len(ids))),len(ids)
    start=ids[0]
    # Ignore black back buffers during map startup without moving the animation.
    def visible(i):
        with Image.open(frame(i)) as im:
            return im.getchannel('B').getextrema()[1]>40
    lead=next(i for i in range(10) if visible(start+i))
    samples=[brightness(start+i) for i in (lead,49,188,299,304)]
    print(level, 'frames',start,ids[-1],'startup buffers',lead,'bright pixels', samples,flush=True)
    assert max(samples[0],samples[-1])<2400 and min(samples[1:-1])>4900
    for i in range(start+lead,start+300):
        assert frame(i).stat().st_size>26000,i
    preview.mkdir(exist_ok=True)
    name='Grid' if chart else 'WaterOrb'
    out = preview/(name+'.mp4')
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','60','-start_number',str(start+lead),
            '-i',str(raw/'MovieFrame%05d.png'),'-vf',f'tpad=start={lead}:start_mode=clone','-frames:v','300','-an','-c:v','libx264','-pix_fmt','yuv420p',
            '-crf','14','-preset','fast','-threads','8','-movflags','+faststart',str(out)],check=True)
    check(out)
    for pic,offset in ([(name,188)] if chart else [('Lift',49),(name,188)]):
        shutil.copyfile(frame(start+offset),preview/(pic+'.png'))

def check(out):
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,r_frame_rate,duration','-of','json',str(out)]))['streams'][0]
    assert info['height']==1080 and info['nb_frames']=='300' and info['r_frame_rate']=='60/1',info
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    print(out.name,info,flush=True)

def compare():
    out=preview/'Comparison.mp4'
    sp.run(['ffmpeg','-v','error','-y','-i',str(preview/'Before.mp4'),'-i',str(preview/'Grid.mp4'),
            '-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-crf','15','-c:v','libx264','-preset','fast',
            '-threads','8','-movflags','+faststart',str(out)],check=True)
    check(out)

if __name__=='__main__':
    tag=sys.argv[1] if len(sys.argv)>1 else 'Master'
    encode(tag,'--grid' in sys.argv)
    if '--compare' in sys.argv:compare()
