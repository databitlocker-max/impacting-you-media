"""Impacting You house suspense theme (one track for all reels). 60 bpm, E minor, 64 s."""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=44100; T=64.0; n=int(T*SR); t=np.arange(n)/SR; rng=np.random.default_rng(28)
lp=lambda x,f: sosfilt(butter(2,f,fs=SR,output='sos'),x)
hp=lambda x,f: sosfilt(butter(2,f,btype='high',fs=SR,output='sos'),x)
bp=lambda x,a,b: sosfilt(butter(2,[a,b],btype='band',fs=SR,output='sos'),x)
E1,B1=41.2,61.74
swell=0.8+0.2*np.sin(2*np.pi*t/16-np.pi/2)
drone=np.tanh(1.6*(np.sin(2*np.pi*E1*t)+0.6*np.sin(2*np.pi*B1*t)+0.25*np.sin(2*np.pi*2*E1*t)))*swell
drone+=0.25*lp(rng.standard_normal(n),180)
# heartbeat: lub-dub each beat (60 bpm)
hb=np.zeros(n)
def thump(at,amp,f0):
    i=int(at*SR); L=min(int(0.35*SR),n-i)
    if L<=0: return
    tt=np.arange(L)/SR; hb[i:i+L]+=amp*np.sin(2*np.pi*(f0+50*np.exp(-tt*35))*tt)*np.exp(-tt*11)
for b in np.arange(0,T,1.0):
    thump(b,1.0,48); thump(b+0.22,0.6,44)
# clock tick on 8ths
tick=np.zeros(n)
for k,b in enumerate(np.arange(0,T,0.5)):
    i=int(b*SR); L=int(0.02*SR)
    if i+L<n: tick[i:i+L]+=(1.0 if k%2==0 else 0.55)*hp(rng.standard_normal(L),4000)*np.exp(-np.arange(L)/SR*250)
# ostinato (soft bell/triangle): E3 F#3 G#3 F#3 | E3 F#3 B3 F#3, one note per beat, with echo
notes=[164.81,185.0,207.65,185.0,164.81,185.0,246.94,185.0]
ost=np.zeros(n)
for k,b in enumerate(np.arange(0,T,1.0)):
    f=notes[k%8]; i=int((b+0.5)*SR); L=min(int(1.4*SR),n-i)
    if L<=0: continue
    tt=np.arange(L)/SR
    tone=(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt)+0.1*np.sin(2*np.pi*3*f*tt))*np.exp(-tt*3.2)*np.minimum(1,tt/0.01)
    ost[i:i+L]+=tone
echo=np.zeros(n); d=int(0.375*SR); echo[d:]=ost[:-d]*0.45; echo[2*d:]+=ost[:-2*d]*0.2
ost=lp(ost+echo,2500)
# ostinato enters after 4 bars, builds
ost*=np.clip((t-3.5)/4,0,1)*(0.7+0.3*np.clip((t-20)/20,0,1))
# risers every 16 s ending on downbeat
rise=np.zeros(n)
for end in np.arange(16,T,16):
    L=int(3*SR); i=int(end*SR)-L
    rise[i:i+L]+=bp(rng.standard_normal(L),500,7000)*np.linspace(0,1,L)**3
mix=0.30*drone+0.55*hb+0.10*tick+0.16*ost+0.05*rise
mix*=np.clip(t/1.0,0,1)
mix/=np.max(np.abs(mix))/0.9
st=np.stack([mix, np.roll(mix,300)*0.97],1)
wavfile.write('music/impacting_you_suspense_theme.wav',SR,(st*32767).astype(np.int16)); print('ok')
