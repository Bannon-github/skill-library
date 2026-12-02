import sys; sys.path.insert(0,'/workspace/skill-library/batches/work-2026-12-02')
from lib_s import S
OURS="Values marked (ours) are starting points added by us; the source gives no number for them."
EARLY="If drums are used in the track, kick enters early (~bar 8 / ~10-12 s); only pad/drone before that (Matt's preference)."
S("YduLklXcofM","Pad Sound Design in Wavetable for Beginners | Ableton Live Tutorial",
 "background-pad-sine-plus-saw-lp-460hz-12db-3-voice-unison-20pct-eq-hp-65-lp-4k3-ms-eq-mid-hp-600hz-side-hp-110hz-high-shelf-1k35-pushes-pad-behind",
 "Background pad that sits behind the track: sine + saw (wavetable ~67%) through a 12 dB low-pass at ~460 Hz with no resonance, light 3-voice unison (~20%), EQ high-pass 65 Hz and 12 dB low-pass 4.33 kHz (Q 0.63), then mid/side EQ that high-passes the MID up to ~600 Hz while the SIDES keep lows down to ~110 Hz and get a high-shelf lift from ~1.35 kHz, so the pad lives in the stereo sides, plus a small bell cut",
 "Make a simple, mellow background pad and push it behind the lead elements with mid/side EQ: (1) osc 1 sine (mellow, flute-like), osc 2 saw (wavetable position ~67%) for fullness; (2) 12 dB/oct low-pass at ~460 Hz, no resonance, to tame the brightness; (3) unison (shimmer-type) 3 voices, amount ~20%; (4) EQ: high-pass ~65 Hz (low Q), 12 dB low-pass at ~4.33 kHz with Q 0.63; (5) second EQ in mid/side mode: MID high-passed around 600 Hz (keeps only mids/highs in the centre), SIDES high-passed less (~110 Hz) with a high shelf boost from ~1.35 kHz, plus a small bell cut; this leaves more of the pad on the sides so it sits in the background instead of the mono centre; (6) group the two EQs to A/B; optional kick sidechain for the genre's pump. Example harmony: C - G - C in C Lydian with inversions. Delta vs existing width/mix variants: a concrete mid-vs-side asymmetric high-pass (600 Hz mid vs 110 Hz side) as a 'send to background' placement move for pads.",
 ["Two-oscillator synth (sine + saw or wavetable), 12 dB low-pass, unison; EQ with mid/side mode","Optional sidechain compressor keyed from the kick"],
 [("chord_midi","midi","Background chords (example C-G-C in C Lydian, inversions)",True),("kick_audio","audio","Kick for optional sidechain",False)],
 [("background_pad","audio","Mellow pad with most of its body in the stereo sides, centre clear above ~600 Hz")],
 ["Mid high-pass is set much higher than the side high-pass (source ~600 Hz vs ~110 Hz); the difference is what pushes the pad back.","No filter resonance; steady pitch, no random modulation.","Check mono: the pad will get quieter in mono by design; keep it audible enough (ours: mono loss < 6 dB) if mono playback matters.",OURS,EARLY],
 [("Osc 1 = sine; enable osc 2 = saw (wavetable position ~67%); lower the track volume to compensate.","2 oscillators","Full but bright pad"),
  ("Filter: 12 dB/oct low-pass at ~460 Hz, resonance 0.","Low-pass filter","Mellow tone"),
  ("Unison (shimmer-style) with 3 voices, amount ~20%.","Unison","Gentle thickness and movement"),
  ("EQ 1: high-pass ~65 Hz with a low Q; 12 dB/oct low-pass at ~4.33 kHz, Q 0.63.","EQ","No sub rumble, top rolled off"),
  ("EQ 2 in mid/side mode. MID: high-pass around 600 Hz so the centre keeps only mids and highs.","M/S EQ (mid)","Centre left clear for bass, kick and lead"),
  ("SIDES: high-pass less (~110 Hz) and add a high shelf boost from ~1.35 kHz; add a small bell cut where it builds up.","M/S EQ (side)","Pad's body and air live in the sides, so it sits in the background"),
  ("Group the two EQs and A/B against the source pad; optionally add a kick-keyed sidechain compressor for a light pump.","Group + sidechain","Pad placed behind the track")],
 ["Mid channel energy below 500 Hz is > 12 dB lower than the side channel's in the 150-500 Hz band.","Side channel has more energy above 1.35 kHz than before EQ 2 (shelf boost present).","Spectral peak of the raw pad sits below ~1 kHz after the 460 Hz low-pass; no resonant peak at cutoff.","Mono fold-down: pad remains audible (ours: level drop < 6 dB)."],
 ["pad","background-pad","mid-side","eq","stereo-width","lowpass","unison","mixing","wavetable"])
