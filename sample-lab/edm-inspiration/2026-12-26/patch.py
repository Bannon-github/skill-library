import sys
src=open(sys.argv[1]).read()
def rep(a,b):
    global src
    assert src.count(a)==1,(a[:60],src.count(a)); src=src.replace(a,b)
def rng_(a,b,new):
    global src
    i=src.index(a); j=src.index(b,i); src=src[:i]+new+src[j:]
rep('"""EDM inspiration 2026-12-25','"""EDM inspiration 2026-12-26 - Brightline (inspired by Avicii Levels). Progressive house, B minor, 126 BPM.\nBased on 2026-12-25')
rep('default_rng(20261225)','default_rng(20261226)')
rng_('SCALE_G = [','ev_lead, ev_harm = []','''SCALE_G = [54, 55, 57, 59, 61, 62, 64, 66, 67, 69, 71, 73, 74, 76, 78, 79]
def third_below_g(m):
    return SCALE_G[max(0, SCALE_G.index(m) - 2)]
# Original staggered progressive-house hook (starts on beat 3), fixed pitches B3-D5
def V(l, v): return [(a, b, m, d, v) for (a, b, m, d) in l]
HOOK_A = [(0,2.0,66,.5),(0,2.5,66,.5),(0,3.0,69,.5),(0,3.5,71,.5),
          (1,0.0,71,1.0),(1,1.0,69,.5),(1,1.5,67,1.0),(1,2.5,66,.5),(1,3.0,67,1.0),
          (2,0.0,66,1.5),(2,2.0,66,.5),(2,2.5,66,.5),(2,3.0,69,.5),(2,3.5,74,.5),
          (3,0.0,73,1.0),(3,1.0,71,.5),(3,1.5,69,1.5),(3,3.0,64,1.0)]
HOOK_B = [(4,2.0,66,.5),(4,2.5,66,.5),(4,3.0,69,.5),(4,3.5,71,.5),
          (5,0.0,74,1.0),(5,1.0,71,.5),(5,1.5,67,1.0),(5,2.5,71,.5),(5,3.0,69,1.0),
          (6,0.0,66,1.5),(6,2.0,69,.5),(6,2.5,66,.5),(6,3.0,64,.5),(6,3.5,62,.5)]
MEL_DROP1 = V(HOOK_A + HOOK_B + [(7,0.0,64,2.0),(7,2.0,61,2.0)], 90)
MEL_DROP2 = V([(0,0.0,62,1.5),(4,0.0,62,1.5)] + HOOK_A + HOOK_B + [(7,0.0,64,1.0),(7,1.0,66,1.0),(7,2.0,69,2.0)], 96)
MEL_BRK = V([(0,0,62,2),(0,2,66,2),(1,0,67,3),(1,3,66,1),(2,0,66,2),(2,2,69,2),(3,0,64,3),(3,3,61,1),(4,0,62,2),(4,2,59,2),(5,0,62,4)], 76)
MEL_OUTRO = V([(0,2,66,.5),(0,2.5,66,.5),(0,3,69,1),(1,0,71,2),(1,2,67,2),(2,0,66,2),(2,2,62,2),(3,0,61,2),(3,2,64,2),(4,0,66,5.5)], 72)
''')
rep('''        for (bt, ln) in pat:
            bass_note(root, tb(b) + bt * BEAT, ln)''','''        for k in range(4):
            bass_note(root, tb(b) + (k + 0.5) * BEAT, 0.42)''')
rng_('for b in drum_bars:','for (b0, b1) in (SEC["build1"], SEC["build2"]):\n    for b in (b1 - 2','''for b in drum_bars:
    ks = [0.0, 1.0, 2.0, 3.0]
    if b in (GROOVE[-1], DROP1[-1], DROP2[-1]): ks = [0.0, 1.0]
    elif b in GROOVE and b < GROOVE[0] + 2: ks = [0.0, 2.0]
    for k in ks:
        put(kick, KICK, tb(b) + k * BEAT, 1.0 if k in (0.0, 2.0) else 0.9)
        kick_times.append(tb(b) + k * BEAT)
    if b in (DROP1[-1], DROP2[-1]): continue
    for k in (1.0, 3.0):
        if b == GROOVE[-1] and k == 3.0: continue
        put(dr, SNARE, tb(b) + k * BEAT, 0.55 if b in GROOVE else 0.80)

''')
open(sys.argv[2],'w').write(src)
