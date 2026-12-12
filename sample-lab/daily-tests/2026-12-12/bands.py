import soundfile as sf, numpy as np, sys
from scipy import signal as sg
x,sr=sf.read(sys.argv[1])
f,P=sg.welch(x[:,0],sr,nperseg=16384); P=P+sg.welch(x[:,1],sr,nperseg=16384)[1]
cs=np.array([63*2**k for k in range(8)])
lv=np.array([10*np.log10(P[(f>=c/2**.5)&(f<c*2**.5)].sum()) for c in cs])
sel=cs>=126; k,b=np.polyfit(np.log2(cs[sel]),lv[sel]-10*np.log10(cs[sel]),1)
print([(int(c),round(l-(k*np.log2(c)+b+10*np.log10(c)),1)) for c,l in zip(cs,lv)])
