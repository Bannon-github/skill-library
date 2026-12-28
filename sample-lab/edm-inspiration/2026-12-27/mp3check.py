import soundfile as sf, numpy as np, scipy.signal as sg, pyloudnorm as pyln, sys
x,sr=sf.read(sys.argv[1]); m=x.mean(1)
h=sg.sosfiltfilt(sg.butter(4,4000,'high',fs=sr,output='sos'),m)
def sm(v,ms): k=int(sr*ms/1000); return np.convolve(np.abs(v),np.ones(k)/k,'same')
e3=sm(h,3); e200=sm(h,200); s=int(.5*sr)
c=np.where(e3[s:]>2.5*(e200[s:]+1e-6))[0]
print('lufs',round(pyln.Meter(sr).integrated_loudness(x),2),'clicks',len(set(np.round((c+s)/sr,1))),'len',round(len(x)/sr,2))
