# Brightness and air at the source for pads and textures

Goal: Make pads bright and airy from the start (instead of boosting treble at the end): choose harmonically rich oscillators, open and key-track the filter, add octave/fifth layers, excite upper harmonics, add a quiet air-noise layer, brighten before reverb and only then a gentle shelf.

**Theory:** Perceived brightness tracks spectral centroid, which rises with energy in upper harmonics. EQ can only boost what exists; saturation/exciters create new harmonics; octave layers add bright partials that are musically related.

**Hear it:** `sample-lab/theory/brightness_air.py`

## Workflow
1. Measure first: spectral centroid of the pad vs a reference (ambient pads ~1.5-3 kHz; dark tests sat ~0.8 kHz).
2. Oscillator: saw/supersaw or bright wavetable frames rather than sine/triangle; keep enough harmonics (no low-passed sources).
3. Filter: cutoff 3-6 kHz, key-tracking 50-100%, filter env to open on attack; avoid treble-cut on the pad.
4. Layer: octave-up sine/triangle or glock/bell partials at -12 to -18 dB; pluck/struck layers bring natural brightness.
5. Exciter: high-pass a copy at ~3 kHz, saturate (tanh/tube), blend -12 dB; or pitch-shift +12 in reverb (shimmer).
6. Air: high-passed noise >8 kHz at -24 to -30 dB following the pad envelope.
7. Brighten before reverb/delay (pre-send), not on the master; finish with a gentle 10-12 kHz shelf (+1-3 dB) only if needed.
8. Check harshness at 2-5 kHz and on small speakers; re-measure centroid.
9. Hear the theory: run `/home/box/audio-tools/bin/python sample-lab/theory/brightness_air.py` from the repo root and compare the sections; reuse its functions as a starting point for renders.

### Start-bright-then-filter pad: pick a harmonically rich (buzzy/bright) oscillator, odd unison 5-9, slow wavetable-position sweep, then low-pass to smooth it (keeping top-end headroom to automate back in), big low-cut reverb, low-cut EQ and a stereo imager to pull the pad around the listener; plus an attack-removed swell pad from any played source
Source: [Sound Design - Ambient Pads and Atmospheres](https://www.youtube.com/watch?v=TosV3erGfsg) · was `start-bright-then-filter-pad`
- Set amp attack and release to about 400-500 ms each as a starting point, then tailor to the part.
- Choose a bright, buzzy, harmonically rich oscillator (a saw, or a PWM/analog-style wavetable). Try many; keep the one with the most high-end energy and character.
- Unison: an odd voice count (5, 7 or 9) gives a solid centre voice with voices spread either side; below 5 is not lush, above 9 costs CPU. For a rougher 'organic' pad, use an even count (e.g. 4): no centre voice gives a slightly unstable, edgy quality. Detune stays static.
- Optional motion: route a slow LFO or long envelope to wavetable position so it sweeps gently through the table.
- Low-pass the tone inside the synth (12 or 18 dB/oct; 18 gives a more pronounced cutoff) until smooth, then raise volume to compensate. Use the filter rather than an EQ so the cutoff can be automated to reintroduce highs for builds.
- Space: a very large reverb at high mix with plenty of low-cut (filter before or after reverb, either order works), then an EQ cutting excess low end and optionally a second reverb.
- Add a stereo imager after the reverbs and A/B: without it the pad sits far in front; with it the pad wraps around the listener.
- Swell variant: play chords or a melody on any source (guitar, piano, vocal), start slightly before the bar, and put a gain envelope first in the chain that rises from 0 at the bar so the attack is removed. Then low-cut EQ, imager, and reverb, which is now fed only by the swell.

### Ambient air layer from a field recording: HPF out traffic lows, subtle harmonic exciter for upper sparkle, light high-end lift; keep it subtle to avoid glassy mess
Source: [Ambient Step by Step Tutorial - Techniques and Processing: Creating Ambient Environment Soundscapes](https://www.youtube.com/watch?v=HPDGp6b829s) · was `field-recording-hpf-exciter-air-layer`
- Place a field recording on its own track above the ambient bed. Solo and find the useful high detail (e.g. a bird call) and the muddy low end (traffic / human noise pollution).
- High-pass the recording to remove the low-end pollution. Expect the bed to sound a bit colder/thinner — that is intended before air is restored.
- Add a subtle harmonic exciter / upper-band enhancer ('fresh air' style) to excite upper frequencies so the clip sounds less dull and distant calls poke through. Keep the amount very low.
- Optionally add a small high-end shelf/boost for the same emphasis. A/B against the bed; if it turns glassy or harsh, back off exciter then shelf.
- Optional motion (same chain idea on a second ambience layer): duplicate with time-stretch/smear automation alternating wet/dry, and/or slow tremolo with changing rate that also pans L↔R for headphone width. Keep levels under the musical bed.
- In the full mix, verify the air layer adds space above ~ several kHz without muddying the pad/drone. Use storytelling markers (a single call → larger event) if arranging a nature-to-elsewhere transition.

### Synth-native noise air: noise osc on its own low-pass with a fast envelope for bright attack, shelved tape-noise bed boosted near 6 kHz, +24 st noise layer on bass, envelope-following tuned noise on drums, parallel master noise chain
Source: [How to Use White Noise in Your Music](https://www.youtube.com/watch?v=-yzW0DZuo40) · was `synth-noise-osc-split-filter-env-air-plus-tuned-noise-layers`
- Noise bed: put a long tape-hiss/white-noise sample on its own track and hold one note for the whole section. Add an EQ with a low shelf turned down to clear masking lows (shelf, not a steep low cut), then a smooth bell boost around 6 kHz (the 'brilliance' range) where the noise sounds pleasant.
- Pull the bed way down, then raise it until you just notice it. A/B: without it the mix should sound 'clinical/lifeless'; with it, a little fidelity comes back.
- Synth-native air: in the pad/lead patch, turn on oscillator 2 with a noise wave. Set filter routing to split so osc 1 goes to filter 1 and the noise osc goes to filter 2.
- Set filter 2 to low-pass. Give envelope 2 a sharp spike (fast attack, short decay, no sustain) and route it to filter 2 cutoff in the mod matrix. Lower filter 2's base cutoff until the noise is heard only as a bright, breathy attack, not a steady hiss. Turn resonance down.
- Raise the envelope-to-cutoff amount for more punch, and back off the noise osc level so it isn't detectable as noise. Optionally automate the noise level up over a section as a slow, rising energy element.
- Bass noise layer: group the bass chain and add a parallel chain with a white-noise sample in a sampler, fed by the same MIDI. Add a pitch MIDI effect of +24 semitones so the noise sits two octaves up and its colour follows the notes. Set amp envelope sustain to 0 and tune decay to a short burst; mix it at about -8 dB.
- Drums: put an envelope-following tuned-noise device (noise shaped by the input's envelope, narrow band-pass; Erosion-like) on the kick around 5 kHz for snap, and on the snare around 7 kHz. For the snare, switch to decorrelated/wide noise (different L/R) for a stereo burst. The peak level rises, so turn the track down to keep limiter headroom.
- Master noise: make a parallel rack on the master after the other master FX, with a dry chain and a noise chain. In the noise chain, use a noise generator (e.g. a delay's noise feature) with input at about -40 dB or none. Filter the noise and modulate the two filters with slow, unsynced LFOs set out of phase with each other, plus an optional small resonant hump. Sneak it in.
- Map every noise addition to one mute/macro key and A/B the full mix with and without the noise.

### Key-tuned noise pad: blend two recordings (one with voices/ambience, one with harsh white-noise content), bounce them, then boost a single very narrow (max-Q) EQ band at the key's root frequency (e.g. 440 Hz for A) to full gain and duplicate that EQ 3-5 times until a sine-like tone emerges; freeze/flatten (bounce in place), load into a sampler with the root note set to that pitch, play chords so the noise is in key, add filter attack, reverb and delay, light sidechain ducking to the beat, and automate EQ over the arrangement to bring more or less noise in
Source: [How To Make Pads From Noise/Recordings Like Burial | Inspired By...](https://www.youtube.com/watch?v=Aqe3ISng8jA) · was `noise-recording-tuned-to-key-stacked-max-q-eq-boosts-at-root-freeze-flatten-chromatic-sampler-pad-attack-verb-delay-sidechain-eq-automation`
- Blend sections of two recordings (one with voices/ambience, one with harsh noise), bounce to one clip and raise gain.
- Add an EQ band at the key root (e.g. 440 Hz for A) at maximum Q and maximum gain, with the fader down first.
- Duplicate that EQ until the pitch is clearly audible (3 copies, up to ~5 for quiet sources).
- Freeze and flatten (bounce in place) the result.
- Load it into a sampler with the root note set to the tuned pitch (A); play chords from MIDI. Speech becomes unintelligible because each key plays at a different rate.
- Lengthen the amp/filter attack so chords swell, then add reverb and delay to blur leftover details.
- Set the sample start a little in and loop a section with a crossfade so every note doesn't begin on the same recognisable spot.
- Add a compressor sidechained to the beat (fast attack, eased release) so the pad ducks; automate the EQ over the arrangement (low-passed in some sections, more noise in others).

### Four-role atmospheric pad with air built in at the source: low-passed low wavetable layer, high-passed harsh high layer an octave up on an unsynced morph rate, an unfiltered octave-up triangle for tone, and a key-tracked noise sample through the same high-pass; then chorus, a little phaser/flanger, ping-pong delay, reverb and EQ placement
Source: [How to Create Unique PADS in VITAL, Serum and Phaseplant](https://www.youtube.com/watch?v=0qOs9e5UwAU) · was `four-role-atmospheric-pad-lp-low-wavetable-hp-harsh-high-layer-octave-up-triangle-key-tracked-noise-sample-chorus-phaser-flanger-delay-reverb-eq-placement`
- Osc 1 (low layer): choose a smooth wavetable, LFO 1 (1 bar) -> wavetable position, add unison and a slow attack, send to filter 1 low-pass and bring the cutoff down.
- Osc 2 (high layer): choose a harsh/digital wavetable with rich highs, +1 octave, LFO 2 -> position at a free rate in seconds (not tempo-synced) so it morphs out of step with osc 1, unison, send to filter 2 set to HIGH-PASS.
- Osc 3 (tonal layer): basic triangle, +1 octave, unison, bypass the filters.
- Noise/sample osc: load a steady broadband sample (e.g. box fan), turn keyboard tracking on and tune it to osc 3, route through the high-pass filter.
- Balance the four layers; the high layer may sound piercing alone but sits once blended.
- FX: chorus; then a phaser and a flanger mixed in a little (flanger feedback down).
- Ping-pong delay with one side at 1/4, then a long, large reverb with mix up; skip the reverb filter.
- EQ to place the pad (cut lows for a high pad, cut highs for a deep pad); if still too bright/tonal/noisy, rebalance the source layers.
- Map one macro to the unison detune of oscs 1-3 for later tweaking.

### Dedicated exciter/air recipe: isolate a presence band (around 3 kHz), drive it into slight distortion so new harmonics appear around 8 kHz, blend those in subtly, then tune the frequency control to the narrow point where it just starts doing something and stop before it turns gritty or crackly; use it to pull a pad/guitar/noise source forward out of its own reverb
Source: [Airwindows Exciter: Free Mac/Windows/Linux/Pi AU/VST](https://www.youtube.com/watch?v=u76m19NKFmA) · was `band-exciter-3k-band-slight-distortion-harmonics-near-8k-subtle-blend-tune-frequency-to-just-before-grit-separate-source-from-reverb`
- Split the source: on a parallel copy, isolate the band around ~3 kHz (HP ~3 kHz 12 dB/oct, or BP centred at 3 kHz, ours).
- Drive the band copy into slight distortion (soft clip / tanh, ~3-6 dB drive ours) so new harmonics form around ~8 kHz; optionally HP the result again above ~5 kHz (ours) to keep only the new overtones.
- Blend the excited copy under the dry signal from silence, calibrated so you can barely hear it (start ~-18 to -12 dB ours).
- Calibrate by exaggeration: temporarily push amount to maximum ('full sandpaper') and sweep the frequency/range control to hear where the overtones land on this source.
- Back the amount off and fine-tune frequency to the narrow point where the effect just becomes noticeable but before it turns gritty.
- On reverb-heavy or deep-reverb material, set the frequency higher to reduce crackling through the ambience; on transient sources check that no extra click is added to the onset and pull it back if so.
- A/B in the full mix: the excited source should separate from the background reverb; if everything else now sounds over-saturated, reduce the blend.

### Exciter as a send/insert: run the exciter fully wet on a parallel send (or its mix mode on an insert), set the excited blend around 5-8 of 10 for melodic parts, use input drive to choose how much grunge, and always follow it with EQ plus a compressor or limiter to control the added edge; automate the send to change the effect through the track
Source: [How to Use the Waves Aphex Vintage Aural Exciter Plugin](https://www.youtube.com/watch?v=-MGcBX0zYjc) · was `aural-exciter-parallel-send-full-wet-blend-5-8-of-10-input-drive-sets-grunge-compressor-or-limiter-after`
- Pick routing: on a send/return, put the exciter on the return at 100% wet and blend with the send level; on an insert, use a mix/parallel mode so dry and excited signal are blended inside the device.
- Turn off any emulated mains hum and noise; leave output at unity (0 dB).
- Melodic/vocal-like sources: set the excited blend around 5-8 of 10 (source sweet spot ~7) and moderate input.
- Transient sources: clap — blend ~5.5-6 of 10, input pushed to ~+12-15; kick — input ~3 with blend at 10 in insert-mix mode.
- Raise or lower input to set grunge: more input = more grunge and fatness.
- Place EQ and a compressor or limiter after the exciter to control the added edge (source: compressor or low/high-level dynamics after it; A/B shows it is better with it in).
- Automate the send level by section, e.g. more excitation at an intro so it cuts at the start, less in denser sections.

### High-frequency harmonic exciter: cutoff targeting above 4-8 kHz, wet-only harmonic audit, tape/tube color and conservative blend
Source: [How to use audio enhancers (exciters)](https://www.youtube.com/watch?v=-nExQ2gNkTk) · was `high-frequency-harmonic-exciter-wet-audit-and-conservative-blend`
- Insert a spectrum analyzer after the source track or bus and observe its existing upper-harmonic energy (focusing on the 4-8 kHz region).
- Insert a harmonic exciter before the analyzer and set its high-pass/cutoff threshold so harmonics are generated only above the target high-frequency point (demo: around 4-8 kHz or 7 kHz for air-only enhancement).
- Solo the exciter's harmonic-only (wet) signal so you hear only the generated overtones without the dry source, and compare saturation topologies (e.g. tape vs tube/triode warmth) to choose the harmonic color that fits the instrument.
- Exit wet-solo to hear the full mix, raise harmonics/drive until you can just notice added brightness (confirming subtle lift on the analyzer), then take a small step back so it never crosses into harshness.
- If using a two-band exciter and adding low-band harmonics for warmth, apply very light drive to the low band (stopping well before audible fuzz since lows distort easily) and fine-tune overall balance with dry/wet controls.

### Bright plucky dual-octave saw top lead: 0/0/+1 oct saws, 959 ms pluck decay, 359 Hz low cut, 8.96 s high-passed reverb and 9-11 kHz air shelf
Source: Production Music Live (PML) Melodic Techno Leads Excerpt: Lead 5 (Bass Lead) & Lead 6 (Less Is More) — Lead 6: Sound Design & Chain · was `plucky-dual-octave-saw-top-lead-with-high-pass-long-reverb-and-air-shelf`
- Initialize two basic sawtooth oscillators in mono voicing with Random Phase at 0%: set Osc A to Oct 0 (phase 180 deg, unison 1) and Osc B to Oct +1 (phase 0 deg, unison 1) for a bright dual-octave saw core.
- Route both oscillators through a 12 dB/oct Moog-style low-pass filter (MG Low 12, low resonance) and shape a plucky amp envelope: Attack 0.5 ms (raise to 2-5 ms if clicking), Hold 0 ms, Decay ~959 ms (exponential curve), Sustain -48 dB (near silence), Release ~1.43 s.
- Add subtle width in the synth FX rack with a light 4-voice Hyper/chorus + small Dimension expander, followed by a gentle secondary 12 dB/oct low-pass filter to round off raw saw fizz.
- Insert a pre-reverb EQ with a steep high-pass (low cut) around 359 Hz (up to ~450 Hz on a second harmony layer) and a gentle top roll-off if needed, carving out the low-mid body already occupied by the piano and pads.
- Insert a long, airy reverb: Input Filter Lo Cut at 830 Hz (Q ~5.85), Predelay 2.5 ms, Size 100%, Decay ~8.96 s, Stereo 100%, Diffusion 60%, Scale 40%, subtle chorus modulation (0.02 Hz), Dry/Wet 20% (plus optional hall send around -7 dB).
- Insert a post-reverb EQ with a smooth high-shelf air boost at 9.4-11.4 kHz (+4.6 dB, Q 0.71 on Lead 1; up to +9.5 dB, Q 0.42 on a softer secondary harmony layer) to lift the wet sheen into the top of the mix.

### Warmth saturation that adds both odd and even harmonics, with built-in high roll-off and optional high-shelf restore
Source: ['Analog Warmth' in Ableton Live?](https://www.youtube.com/watch?v=HyzuC0Ym9j8) · was `warmth-saturation-odd-plus-even-harmonics-lowpass-and-high-shelf-restore`
- Insert the warmth/saturation stage on the source. If it lives inside a chorus or phaser/flanger device, set the modulation amount and rate to zero (or switch to a non-modulating mode) and bypass/enable it to confirm there is no audible chorusing; prefer the chorus-style host over a phaser/flanger host because the latter always leaves some phasing.
- Raise the warmth amount gradually and listen: the signal becomes more distorted and crunchy and loses some high-frequency content, giving a warm lo-fi character. Test on a pad, a simple plucky analog-style bass, and a drum loop.
- Audit the harmonics with a spectrum analyzer on a 100 Hz sine test tone: as warmth rises the fundamental stays about the same level while new partials appear at every integer multiple (200, 300, 400, 500 Hz ...), i.e. both odd and even harmonics.
- Compare against a standard saturator on the same sine (e.g. drive +7 dB with output -7 dB): it produces mainly odd multiples (300, 500, 700, 900 Hz). Choose the odd+even warmth stage when you want that different, fuller character.
- Check the filtering: feed white noise and watch the spectrum; as warmth increases, content above roughly 8-10 kHz rolls off, which adds to the warm aesthetic.
- If the lost highs matter (for example hi-hat clarity in a drum loop), add an EQ after the warmth stage and use a high shelf boosting slightly higher than the 4-5 kHz region, rather than a broad channel-EQ high boost that over-emphasises 4-5 kHz. Expect only a partial restore.

### Dolby-A-style multiband high-band dynamic air enhancement (parallel upward compression without distortion harmonics) and sidechain-filtered transient smoothing
Source: [UAD A-Type Multiband Dynamic Enhancer | Complete Tutorial & Walkthrough](https://www.youtube.com/watch?v=pJ_mM8s3Cyo) · was `multiband-high-band-dynamic-air-enhancer-parallel-blend-and-sidechain-filter-shaping`
- Insert a multiband dynamic enhancer (or a multiband compressor set to upward compression) on the target pad, vocal, or overhead bus, and verify stereo sidechain linking is enabled for stereo sources.
- Disable or bypass the low-frequency bands (air-only / modified-band configuration) so dynamic upward lift acts exclusively on the high-frequency bands without muddying lows or low-mids.
- Drive the high-band upward enhancement amount strongly (up to ~100% drive) while pulling the parallel wet/dry mix down to a conservative ~10-15% starting point (e.g. 12%) so quiet top-end air is lifted smoothly without harshness.
- Tailor detector sensitivity with the sidechain filter: engage a high-pass filter when low-end energy triggers excessive gain reduction, or a tilt filter when you want the detector more responsive to upper frequencies; toggle between variable dynamic ratio (gentler at low drive) and fixed 4:1 ratio (more consistent response).
- For bright, spiky sources with excess transient harshness or noise, switch to the inverse downward-expansion (decode/expand) mode instead of excite/air to gently smooth spiky highs and attenuate low-level noise between hits; level-match bypass to confirm net clarity improvement.
