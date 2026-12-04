"""Compare the smooth loops against both the last take and the uniform rings. No interpolated frames."""
from pathlib import Path
import json
from encode import preview, sp, check


def compare(before, after, name, detail=False):
    sources = [preview/before, preview/after]
    title = name + ('Detail' if detail else 'Comparison')
    out = preview/(title+'.mp4')
    # Preserve 1:1 pixels. Replay 150 consecutive frames at half speed.
    crop = 'crop=640:472:220:128' if detail else 'crop=720:1080:180:0'
    speed = 'trim=start_frame=138:end_frame=288,setpts=2*(PTS-STARTPTS),' if detail else ''
    labels = ['上一版', '闭合水环'] if name == 'Smooth' else ['均匀宽度', '渐变宽度']
    font = Path('C:/Windows/Fonts/msyh.ttc')
    parts = []
    for i, label in enumerate(labels):
        filters = speed+crop
        if font.is_file():
            color = '0xD4E2ED' if i == 0 else '0x98F0FF'
            filters += (r",drawtext=fontfile='C\:/Windows/Fonts/msyh.ttc':text='"
                        +label+f"':fontsize=20:fontcolor={color}:x=15:y=16:box=1:boxcolor=0x021420@0.62:boxborderw=5")
        parts.append(f'[{i}:v]{filters}[v{i}]')
    parts.append('[v0][v1]hstack=inputs=2[v]')
    sp.run(['ffmpeg','-v','error','-y','-i',str(sources[0]),'-i',str(sources[1]),
            '-filter_complex',';'.join(parts),'-map','[v]','-r','30' if detail else '60',
            '-c:v','libx264','-pix_fmt','yuv420p','-crf','13','-preset','fast','-threads','8',
            '-movflags','+faststart',str(out)],check=True)
    if not detail:
        check(out)
        return
    stats = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))['streams'][0]
    assert (stats['width'], stats['height'], stats['nb_frames'], stats['r_frame_rate']) == (1280,472,'150','30/1')
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    sp.run(['ffmpeg','-v','error','-y','-ss','1.66666','-i',str(out),'-frames:v','1',
            str(preview/(name+'Comparison.png'))],check=True)
    print('Verified',out.name,'150 frames at 30 fps')


if __name__=='__main__':
    for detail in (False, True):
        compare('BeforeClose.mp4', 'WaterOrb.mp4', 'Smooth', detail)
        compare('ClosedOrbit.mp4', 'WaterOrb.mp4', 'Taper', detail)
