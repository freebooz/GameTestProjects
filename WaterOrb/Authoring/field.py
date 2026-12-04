"""Generate periodic noise channels for the moving water. No source footage required."""
import numpy as np
from PIL import Image
from pathlib import Path
rng=np.random.default_rng(731)
n=1024
f=np.fft.fftfreq(n)*n
r=np.hypot(f[None,:],f[:,None])
def channel(lo,hi,slope):
    kernel=np.exp(-((r/hi)**4))*(1-np.exp(-(r/lo)**4))/np.maximum(1.,r)**slope
    z=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*kernel).real
    return np.uint8(np.clip(127.5+z*45/z.std(),0,255))
out=Path(__file__).resolve().parents[1]/'SourceArt'
out.mkdir(exist_ok=True)
Image.fromarray(np.stack([channel(2,12,1.6),channel(3,28,1.56),channel(5,110,1.46),channel(21,210,1.28)],axis=-1)).save(out/'T_Currents.png')
