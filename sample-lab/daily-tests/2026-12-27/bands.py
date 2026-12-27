#!/usr/bin/env python3
import sys, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1])
if x.ndim > 1: x = x.mean(1)
X = np.abs(np.fft.rfft(x)) ** 2
f = np.fft.rfftfreq(len(x), 1 / sr)
tot = X.sum() + 1e-12
for a, b in [(20, 60), (60, 150), (150, 400), (400, 1000), (1000, 2500), (2500, 6000), (6000, 12000), (12000, 20000)]:
    m = (f >= a) & (f < b)
    print(f"{a:>5}-{b:<5}Hz: {10*np.log10(X[m].sum()/tot+1e-12):6.1f} dB")
