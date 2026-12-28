import sys
src=open(sys.argv[1]).read()
def rep(a,b):
    global src
    assert src.count(a)==1,(a[:60],src.count(a)); src=src.replace(a,b)
def rng_(a,b,new):
    global src
    i=src.index(a); j=src.index(b,i); src=src[:i]+new+src[j:]
rep('"""EDM inspiration 2026-12-26','"""EDM inspiration 2026-12-27 - Fading Coast (inspired by Alan Walker Faded). Melodic EDM, E minor, 90 BPM.\nBased on 2026-12-26')
rep('default_rng(20261226)','default_rng(20261227)')
rng_('SCALE_G = [','ev_lead, ev_harm = []','''SCALE_G = [52, 54, 55, 57, 59, 60, 62, 64, 66, 67, 69, 71, 72, 74, 76, 78, 79]
def third_below_g(m):
    return SCALE_G[max(0, SCALE_G.index(m) - 2)]
# Original repeated-note melodic hook in E natural minor, fixed pitches E4-E5
def V(l, v): return [(a, b, m, d, v) for (a, b, m, d) in l]
HOOK_A = [(0,0,71,.5),(0,.5,71,.5),(0,1,71,.5),(0,1.5,74,.5),(0,2,71,1),(0,3,67,1),
          (1,0,69,.5),(1,.5,69,.5),(1,1,69,.5),(1,1.5,72,.5),(1,2,71,1),(1,3,64,1),
          (2,0,67,.5),(2,.5,67,.5),(2,1,67,.5),(2,1.5,71,.5),(2,2,72,1),(2,3,71,.5),(2,3.5,69,.5),
          (3,0,66,1.5),(3,1.5,67,.5),(3,2,69,2)]
HOOK_B = [(4,0,71,.5),(4,.5,71,.5),(4,1,71,.5),(4,1.5,74,.5),(4,2,76,1),(4,3,74,1),
          (5,0,72,.5),(5,.5,72,.5),(5,1,72,.5),(5,1.5,71,.5),(5,2,69,1),(5,3,64,1),
          (6,0,67,1),(6,1,69,.5),(6,1.5,71,.5),(6,2,72,1),(6,3,71,1),
          (7,0,69,1.5),(7,1.5,66,.5),(7,2,64,2)]
MEL_DROP1 = V(HOOK_A + HOOK_B, 90)
MEL_DROP2 = V(HOOK_A + HOOK_B, 96)
MEL_BRK = V([(0,0,64,2),(0,2,67,2),(1,0,69,3),(1,3,67,1),(2,0,67,2),(2,2,71,2),(3,0,69,2),(3,2,66,2)], 74)
MEL_OUTRO = V([(0,0,71,1),(0,1,71,1),(0,2,67,2),(1,0,69,2),(1,2,64,2),(2,0,67,2),(2,2,71,2),(3,0,64,4)], 64)
''')
open(sys.argv[2],'w').write(src)
