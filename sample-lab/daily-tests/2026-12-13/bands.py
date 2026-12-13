import sys, soundfile as sf, numpy as np
x,sr=sf.read(sys.argv[1]); f=np.fft.rfftfreq(len(x),1/sr); P=np.abs(np.fft.rfft(x[:,0]))**2+np.abs(np.fft.rfft(x[:,1]))**2
c=63*2.0**np.arange(8); ob=np.array([10*np.log10(P[(f>=k/1.414)&(f<k*1.414)].sum()) for k in c])
d=ob-10*np.log10(c); s=slice(1,8); k,b=np.polyfit(np.log2(c[s]),d[s],1)
print('bands',np.round(ob-ob.max(),1),'tilt',round(k,2),'dev',np.round(d-(k*np.log2(c)+b),1))
