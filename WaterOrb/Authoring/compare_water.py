"""Side by side with the preceding lake version, preserving source pixel scale."""
from encode import preview,sp,check

def pair():
    old=preview/'BeforeVortex.mp4'
    new=preview/'WaterOrb.mp4'
    out=preview/'WaterStudy.mp4'
    sp.run(['ffmpeg','-v','error','-y','-i',str(old),'-i',str(new),'-filter_complex',
            '[0:v]crop=720:1080:180:0[a];[1:v]crop=720:1080:180:0[b];[a][b]hstack=inputs=2[v]',
            '-map','[v]','-crf','14','-pix_fmt','yuv420p','-c:v','libx264','-preset','fast',
            '-threads','8','-movflags','+faststart',str(out)],check=True)
    check(out)
    sp.run(['ffmpeg','-v','error','-y','-ss','3.133333','-i',str(out),'-frames:v','1',
            str(preview/'WaterStudy.png')],check=True)
    sp.run(['ffmpeg','-v','error','-y','-i',str(out),'-vf','crop=1440:390:0:614','-crf','14',
            '-c:v','libx264','-movflags','+faststart',str(preview/'VortexDetail.mp4')],check=True)
    sp.run(['ffmpeg','-v','error','-y','-i',str(out),'-vf','crop=1440:602:0:0','-crf','14',
            '-c:v','libx264','-movflags','+faststart',str(preview/'OrbitDetail.mp4')],check=True)

if __name__=='__main__':pair()
