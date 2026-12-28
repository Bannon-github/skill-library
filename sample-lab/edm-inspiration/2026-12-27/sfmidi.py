import struct, subprocess, os
import numpy as np, soundfile as sf
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
PPQ = 480
def vlq(n):
    out = [n & 0x7f]; n >>= 7
    while n: out.append((n & 0x7f) | 0x80); n >>= 7
    return bytes(reversed(out))
def write_midi(path, events, bpm, program, channel=0, bank=0):
    # events: list of (start_beat, dur_beats, note, vel)
    ev = [(0, 0, bytes([0xFF, 0x51, 0x03]) + int(60e6 / bpm).to_bytes(3, 'big')),
          (0, 1, bytes([0xB0 | channel, 0, bank])), (0, 1, bytes([0xC0 | channel, program])),
          (0, 1, bytes([0xB0 | channel, 91, 0])), (0, 1, bytes([0xB0 | channel, 93, 0]))]
    for s, d, n, v in events:
        a = int(round(s * PPQ)); b = int(round((s + d) * PPQ))
        ev.append((a, 3, bytes([0x90 | channel, n, v]))); ev.append((max(b, a + 1), 2, bytes([0x80 | channel, n, 0])))
    ev.sort(key=lambda e: (e[0], e[1]))
    trk = b''; last = 0
    for t, _, data in ev:
        trk += vlq(t - last) + data; last = t
    trk += vlq(0) + b'\xff\x2f\x00'
    hdr = b'MThd' + struct.pack('>IHHH', 6, 0, 1, PPQ)
    open(path, 'wb').write(hdr + b'MTrk' + struct.pack('>I', len(trk)) + trk)
def render_sf(events, bpm, program, total_sec, out, channel=0, gain=0.6):
    mid = out + '.mid'; write_midi(mid, events, bpm, program, channel)
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', str(gain), '-r', '48000', '-o', 'synth.reverb.active=0',
                    '-o', 'synth.chorus.active=0', '-F', out, SF2, mid], check=True, capture_output=True)
    x, sr = sf.read(out, always_2d=True)
    n = int(round(total_sec * sr))
    if len(x) < n: x = np.vstack([x, np.zeros((n - len(x), 2))])
    return x[:n]
