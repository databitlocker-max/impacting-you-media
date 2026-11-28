"""Mix reel audio: house suspense theme + word ticks + scene whooshes. Usage: make_audio.py events.json theme.wav out.wav"""
import json, sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
ev=json.load(open(sys.argv[1])); sr,th=wavfile.read(sys.argv[2]); out=sys.argv[3]
SR=44100; assert sr==SR
th=th.astype(float)/32768; T=ev["total"]; n=int(T*SR); t=np.arange(n)/SR
if len(th)<n: th=np.concatenate([th]*(n//len(th)+1))
mus=th[:n].copy()
end_start=ev["scenes"][-1]
mus*=np.clip(1-(t-(end_start+0.6))/2.2,0,1)[:,None]   # music fades out on the end card, like reel #028
rng=np.random.default_rng(7); hp=lambda x,f: sosfilt(butter(2,f,btype='high',fs=SR,output='sos'),x)
bp=lambda x,a,b: sosfilt(butter(2,[a,b],btype='band',fs=SR,output='sos'),x)
fx=np.zeros(n)
for c in ev["clicks"]:
    i=int(c*SR); L=int(0.03*SR)
    if i+L<n: fx[i:i+L]+=0.22*hp(rng.standard_normal(L),2500)*np.exp(-np.arange(L)/SR*180)
for s0 in ev["scenes"][1:]:
    L=int(0.6*SR); i0=int(s0*SR)-L
    fx[i0:i0+L]+=0.35*bp(rng.standard_normal(L),300,6000)*np.linspace(0,1,L)**2.2
    i=int(s0*SR); L2=min(int(0.6*SR),n-i); tt=np.arange(L2)/SR
    fx[i:i+L2]+=0.45*np.sin(2*np.pi*(45+60*np.exp(-tt*25))*tt)*np.exp(-tt*7)
mix=0.8*mus+fx[:,None]
mix/=np.max(np.abs(mix))/0.89
wavfile.write(out,SR,(mix*32767).astype(np.int16)); print('ok')
