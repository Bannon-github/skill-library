import soundfile as sf, numpy as np, scipy.signal as sg, sys
from scipy.signal import lfilter
SR=48000
def bw(k,f,x,o=4):
    return sg.sosfilt(sg.butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def sm(x,ms):
    a=np.exp(-1.0/(ms/1000.0*SR)); return lfilter([1-a],[1,-a],x,axis=0)
x,sr=sf.read(sys.argv[1],always_2d=True); m=x.mean(1)
h=bw('high',4000,m)
e3=sm(np.abs(h),3); e200=sm(np.abs(h),200)
r=e3/(e200+1e-6)
idx=np.where(r[SR//2:]>2.5)[0]+SR//2
ev=[];last=-1e9
for i in idx:
    if i-last>0.03*SR: ev.append(i)
    last=i
for i in ev:
    a=max(0,i-int(.01*SR)); b=i+int(.01*SR)
    seg=h[a:b]; w=np.abs(np.fft.rfft(seg*np.hanning(len(seg)))); f=np.fft.rfftfreq(len(seg),1/SR)
    print(round(i/SR,3), 'ratio',round(r[a:b].max(),2),'hfpeak',round(20*np.log10(np.abs(seg).max()+1e-12),1),'hf centroid',int((w*f).sum()/w.sum()), 'beat', round(i/SR/(60/128),2))
