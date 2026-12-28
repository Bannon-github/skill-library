# Bass design: sub, Reese, 808, punchy bass and distortion layering

Goal: Design basses that translate: clean sine sub split from a distorted mid layer, Reese detuned saws, punchy 808 with pitch envelope, archetype punchy basses, sub drops and cinematic distortion stacks; keep kick/bass relationship clear.

**Theory:** Fundamental below ~100 Hz must stay mono and clean; harmonics (100 Hz-2 kHz) make bass audible on small speakers. Detuned saws beat to create Reese movement; fast pitch envelopes create punch.

**Hear it:** `sample-lab/theory/bass_design.py`

## Workflow
1. Pick the root note and check its Hz (e.g. A1 = 55 Hz); tune 808/kick to the key.
2. Sub layer: sine/triangle, mono, low-passed ~100 Hz; never distort it.
3. Mid layer: Reese (3 saws, ±10-20 cents, one octave down), or FM/noise grit; high-pass ~100 Hz then distort/saturate; parallel compress.
4. 808: sine with pitch envelope (+12 st -> 0 in ~35 ms), hold/decay to taste, tube drive for harmonics, glide between notes.
5. Kick relationship: either the kick owns the transient (delay bass attack ~10-30 ms) or sidechain the bass fully to the kick.
6. Sub drop: sine 80 -> 20 Hz over 1/2-2 bars at impacts.
7. Check on small speakers and mono; level bass against a reference.
8. Hear the theory: run `/home/box/audio-tools/bin/python sample-lab/theory/bass_design.py` from the repo root and compare the sections; reuse its functions as a starting point for renders.

## Source techniques (merged, numbers kept)

### Brooding cinematic drone: three pulse-width-morph oscillators, opposed octave detune, single-osc vibrato, LFO PW breathing and split pitch-bend depths
Source: [How to create Massive, Brooding, Cinematic Drones in any Synth](https://www.youtube.com/watch?v=DFLshMLKkHE) · was `brooding-pw-drone-detuned-octave-stack-split-bend`
- Use three oscillators, all set to a pulse-width-shifting square (a square whose pulse width can morph). Square/odd-harmonic content gives the hollow, brooding foundation.
- Osc 1: move the shape slightly away from pure square for a biting edge, use 2 voices slightly detuned, add a slight vibrato, tune -12 semitones.
- Osc 2: keep a square, tune -12 semitones, 4 unison voices detuned very wide.
- Osc 3: leave at the higher (unshifted) pitch, give it a different pulse shape, 2 voices slightly detuned.
- Amp envelope 'pad treatment': slow attack so the sound creeps in, long tapering release.
- Add drama/clash: nudge the two octave-down oscillators by a small fraction in opposite directions (presenter's display: about -12.10 and -11.90) and offset Osc 3 slightly (~.5 in the synth's fine units).
- Restrict vibrato to one oscillator only; the others get none.
- Set pitch-bend range to +-1 so you can bend up and down by small amounts.
- Assign a slow LFO to Osc 3's waveform/pulse-width morph for a little breathing.
- Add a 12 dB low-pass (cascade-style) to tame harshness and map the mod wheel to cutoff; start notes with the mod wheel up and ride it.
- Global FX: reverb with larger size and more wet so it holds on; then a delay (~140 in the presenter's units) with a little feedback and high-pass/low-pass on the repeats.
- Make bends spread: add a small extra pitch-wheel -> tune amount on Osc 1 (~20) and a larger one on Osc 3 (tried ~75, settled near 60 and then pulled slightly lower) so oscillators bend at slightly different rates.

### Cinematic bass FX bed: WT+sub through stacked distortion/compression, then pitch-bend downer
Source: [How To Sound Design Cinematic Basses and Subdrops](https://www.youtube.com/watch?v=PUBMG__czwg) · was `cinematic-bass-distortion-stack-pitch-bend-downer`
- Init WT osc; transpose −12 st. Apply a bend-style warp in small amounts to soften robotic digital WT character. Add modest unison width with reduced detune so it is wide but not chorus-wobbly.
- Stack several distortions and compressors in series. The more extreme the stack, the less the specific WT matters. Use some compressors to bring high-end back; disable multiband modes if the tone goes boxy.
- Place a filter or EQ early in the FX chain and modulate a morph/cutoff with one slow LFO plus a second LFO (different rate, limited depth) so movement is smashed into the distortion.
- Add a second oscillator +12 st with fewer unison voices for air. Keep a sine sub in the patch and intentionally run it through the same FX — bypassing FX shows how much the sub colors the grind; tweak sub pitch for large timbral changes.
- Post: more compression/saturation (soft-clip/inflator-style with low drive), limiter, enable legato/glide. For braams/bends draw a one-shot pitch curve (e.g. 2 bars). For downers invert the pitch gesture and automate filter cutoff with a fast-then-slow asymmetric curve over ~2 bars, optionally keeping lows less affected.

### Design four bass types from scratch with fit-to-kick rules: a punchy 808 (sine, hold and 1.5 s decay, a 35 ms pitch-envelope punch, tube drive, low boost, attack delayed 80-100 ms when the kick already punches), a pluck bass (mono square through an enveloped 24 dB low-pass plus a wide unison top layer), a sidechained saw growl, and a click-free sine sub
Source: [Bass Sound Design: 808s, Plucks, Growls and Sub Bass](https://www.youtube.com/watch?v=H6i55lXAMh0) · was `four-punchy-bass-archetypes-808-sine-hold-decay-35ms-pitch-env-punch-tube-drive-100hz-lift-attack-delay-vs-kick-pluck-mono-square-lp24-env-plus-wide-pwm-unison-saw-growl-lfo-duck-sub-sine-5ms-attack`
- 808 body: sine osc, attack near 0 then raised just enough to remove the click, hold about 300-400 ms, decay about 1.5 s, sustain 0; add a slight bend/warp to the wave for character.
- 808 punch: second envelope (attack about 0.5 ms, hold 0, decay about 35 ms, sustain 0, release about 15 ms) → master/global tune; set the amount between too little and too much.
- 808 FX: tube distortion with mix pulled back, EQ lift around 100 Hz. Play with the drums: if both kick and 808 punch, raise the 808 attack to about 80-100 ms so the kick provides the transient.
- Pluck bass: mono voicing, square osc into a 24 dB low-pass; amp envelope with tiny attack, no hold, low sustain, a bit of release; route the same envelope to cutoff and add a little filter drive.
- Pluck top layer: second osc with a PWM-style wave, 5-7 unison voices, detune set for width, through the same filter at lower level; add reverb and delay with their lows cut; keep lows mono below about 100-150 Hz.
- Growl bass: saw + low-pass, second saw osc with 7-8 unison voices, mono, very short release; draw an LFO shaped like a sidechain duck and route it to both osc levels; put cutoff (and optionally reverb/delay mix) on macros; boost around 140 Hz.
- Sub: sine, 1 voice, mono/legato, attack about 5 ms, short-but-not-instant release; play low.

### Hybrid noise+distortion layer separate from sub/harmonic patch
Source: [Serum Tutorial: White Noise Bass (Copycatt/Chee)](https://www.youtube.com/watch?v=EWe_Fnjcceo) · was `hybrid-noise-distortion-separate-sub-layer`
- Layer A (noise texture): start from a sine (or muted tonal osc), enable noise oscillator/source; set noise level ~50% and adjust noise pitch (~55% in source) to taste.
- Add asymmetric (or similar) distortion ~50% to grit the noise. Filter the noise path (source ~cutoff example in mid-high range) to pull harshness back.
- EQ the noise layer: high-pass/roll off the bottom (Q ~45% to flatten a hump), set HP frequency into the low-mid region so the noise isn’t muddy; optionally trim highs ~−2.5 dB. Mute the tonal osc on this layer if sub will be separate.
- Layer B (harmonics/sub): separate instance/patch for low tones so changing WT/harmonics won’t rewrite the noise timbre. Prefer a harmonically useful wave (transcript favors square) or WT; shape independently.
- Performance trick: hold one noise-layer pitch across moving sub notes so grit stays consistent while bass harmony moves—or map both together if you want noise to track. Blend to taste; for pads, lower distortion and lengthen amps, still keeping noise and WT/filter on independent paths.

### keytracked low-osc bass split with wet delay
Source: [TRAVELER | Behind the Scenes with David Helpling](https://www.youtube.com/watch?v=yJWS77wyVe0) · was `keysol-helpling-keytrack-bass-split-delay`
- Create a simple two-layer patch: mid/high tonal oscillator(s) plus a dedicated low oscillator.
- Modulate the low oscillator’s volume with keyboard tracking so it is strong only in the lower register (left hand / low keys) and fades as you play higher.
- Set delay wet very high (delay almost louder than the dry sound) to showcase modulation/space; filter delay feedback to taste.

### velocity-rewarding hybrid bass and impact
Source: [TRAVELER Track Walkthrough by Venus Theory](https://www.youtube.com/watch?v=jLGz5wq2CRE) · was `keysol-venus-velocity-hybrid-bass-impact`
- Start with dark hybrid oscillators (saw/pulse + optional WT). Fast amp attack, punchy decay, moderate sustain for bass; shorter for impacts.
- Map velocity strongly (near-exponential) to filter cutoff and/or drive so louder playing blooms dramatically.
- For atmospheric use: apply aggressive high-pass on the mix, play high register with pitch bend, and use a broad smooth space-style reverb so hits become huge pads/stingers.
- For deep bass: keep HP low/off, emphasize transient, optionally underscoring with sub; avoid static sine-only subs — keep some transient character.

### Reese bass from three octave-down saws (outer two with 3-voice unison at about 10% detune and zero phase randomization, middle one single voice, outer pair fine-tuned slightly up and down), mono legato always-glide, soft-clip drive, half-mix compressor, resonant high-pass, low-cut reverb, soft-clip saturation, high roll-off, automated high-pass movement, mono below 120 Hz and kick/snare sidechain
Source: [How to Make a HUGE Reese Bass in Vital | Deep Dubstep & DnB Sound Design Tutorial](https://www.youtube.com/watch?v=7OatKTrtmJ8) · was `reese-bass-three-saw-octave-down-mixed-unison-fine-detune-mono-legato-glide-softclip-parallel-comp-hpf-automation-mono-below-120`
- Oscillator 1: basic saw, −12 semitones, unison 3 voices, unison detune ~10%, phase randomization 0. Oscillator 2: saw, −12, one voice. Oscillator 3: same as oscillator 1.
- Fine-tune oscillator 1 slightly up and oscillator 3 slightly down.
- Set voices to 1 (mono), glide about halfway, enable always-glide and legato. Overlap the start of the next MIDI note with the end of the previous one to slide into it; separated notes do not bend.
- Synth FX: distortion in soft-clip mode at about 9 dB drive; compressor placed after the distortion with mix ~50%, release ~36%, attack ~56%.
- Add an EQ with a high-pass filter, a touch of resonance, and the cutoff set into the low-mid. Add a small reverb with its low end removed and a shorter time.
- After the synth: saturator in a soft-sine curve with soft clip on, drive just over 3 dB, output −2 dB. Then an EQ that rolls off the top end and makes a small mid dip.
- Automate the high-pass cutoff so it opens and closes over the phrase, and add a small pitch-wheel drift lane for extra movement. If it sounds muffled, ease the top roll-off back a little.
- Make everything below 120 Hz mono and lower the gain slightly. Add two compressors sidechained to the kick and to the snare so the bass dips on each hit. Optionally resample and chop the result.

### Custom sub-drop: automate a sine from ~80 Hz down to ~20 Hz
Source: [How to make custom bass drops / sub drops in Cubase (tutorial)](https://www.youtube.com/watch?v=FULqquC3-Fc) · was `sub-drop-sine-freq-glide-80hz-to-20hz`
- Create a mono track and insert a sine test-tone generator (or a sine-only oscillator). Name the track as a sub-drop layer.
- Pick a start frequency near 80 Hz (or look up the Hz for your song's root); set end near 20 Hz for a deep trailer-style drop.
- Draw frequency automation from start_hz to end_hz across the chosen length (e.g. 1 bar). Elongate or shorten the automation for brutal long drops vs fast stabs.
- Automate bypass/mute so the generator is only active during the drop window.
- Optional: add bass-harmonic exciters/saturation (e.g. 'max bass'-style) if you want audible upper harmonics; verify on a spectrum that harmonics appear only when desired. Export several lengths/keys into a personal drop folder.

### Clear-bass workflow: low-cut every other part at 100-150 Hz, keep bass notes at 40-80 Hz, then audition three bass-line roles (matching-rhythm, eighth-note pulsing pluck with saw plus same-octave sine and a duck, sustained root per bar) and pick the one that fits
Source: [I Fix A Beginner Producer's Weak Bass (in under 15 minutes)](https://www.youtube.com/watch?v=Z6IUhXyOvFc) · was `three-bassline-roles-clear-sub-40-80hz-lowcut-others-100-150hz-matching-rhythm-vs-eighth-pluck-pulse-vs-sustained-root-per-bar`
- Clean up first: mute or delete the old bass layers, thin out muddy duplicate chord layers, reduce heavy reverb on the lead/piano, and leave small gaps between melody notes so it reads more rhythmic.
- Low-cut every non-bass instrument at a sweet spot between about 100 and 150 Hz. Check the analyzer: nothing else should spill into the sub range.
- Make the bass patch: init synth, shift the octave until the fundamental sits below 100 Hz with notes landing between about 40 and 80 Hz, then use a tight low-pass to focus any waveform toward its lowest frequencies. Try several waveforms; add mid presence by opening the cutoff slightly or with light distortion.
- Option 1, matching bass: copy the chord roots to a new track and cut them to the exact rhythm of the melody, so bass and melody hit together.
- If any bass note gets lost in the chords or piano, move that note down an octave so the two parts sit in separate ranges.
- Option 2, pulsing bass: eighth notes (8 per bar) following the chord roots. Make it a pluck: put a spare envelope on a fully closed cutoff with sustain at zero; use a saw and add a sine at the same octave to thicken it; add a light sidechain-style duck to enhance the pulse.
- Option 3, sustained bass: one bass note per bar on the chord root. If it holds the energy back, try mono with a short glide between notes, or a wider high-unison saw version, optionally with a filter envelope; remember a mono sub sounds more anchored.
- Play the track with each option and pick the one that fits: matching moves the melody along, pulsing gives a tighter foundation, sustained is the calmest.

### Ambient bass with a solid floor: one mono voice with light unison, a single slow retriggered master LFO (about 4 bars) on many timbre targets (wavetable position, both filter cutoffs, drive, formant, FX filter) so everything moves together, an FM macro for grit, and a clean sine sub sent direct-out past the filter while the upper layers are high-passed
Source: [Get BETTER ambient bass EVERY time](https://www.youtube.com/watch?v=MULPJOhSrZ0) · was `ambient-bass-mono-voice-light-unison-one-slow-master-lfo-4-bars-on-12-targets-wt-cutoff-drive-formant-fm-macro-direct-out-sine-sub-hp-upper-layers-mono-below-100-120hz`
- Set the bass to a single voice (mono) and add light unison (the source uses 5 voices on two oscillators) for subtle motion that shows on an oscilloscope without smearing the low end.
- Make one master LFO: retriggered on each note, slow (about 4 bars per cycle), and route it to many destinations at small amounts: wavetable position on both oscillators, filter 1 and filter 2 cutoff, distortion amount, spectral morph/harmonic stretch, a negative formant scale, and the FX distortion's filter and drive.
- Add an FM macro: osc 2 frequency-modulates osc 1 (and vice versa), and the same macro brings in an offset distortion that only starts once FM is applied. Try it an octave up if it is muddy.
- Add an osc-mix macro that fades a third oscillator in from zero.
- For a solid floor, set a sub/extra oscillator to a plain sine with no LFO modulation and route it direct out (past the filter and effects).
- Put a high-pass EQ on the moving layers (or the full patch before the sub joins) so they are cut at the low end and leave room for the sine; balance the sub level by ear.
- Apply bass mono below about 100-120 Hz on the channel (or rely on the single voice), and A/B in the track: the bass should stand out a little and guide the track without dominating.

### Make a sine sub audible on phones and laptops: keep the 20-60 Hz fundamental but add pleasing harmonics in the 60-200 Hz bass range with volume-compensated hard clipping (odd harmonics) and/or an added overtone series (octave, fifth, octave), then scoop the honky low mids, low-pass the fizz, optionally add soft sine layers two and four octaves up, and tilt toward the top only if notes are still unclear
Source: [Create "Audible" Sub Bass in Ableton Live](https://www.youtube.com/watch?v=63FvtgN6Yrc) · was `audible-sub-bass-on-phones-sine-sub-20-60hz-plus-harmonics-60-200hz-volume-compensated-hard-clip-overtone-series-octave-fifth-low-mid-scoop-lowpass-plus-2-4-octave-sines-fast-comp-tilt`
- Check the sine sub on an analyzer: only the fundamental shows, inside 20-60 Hz, and the notes are hard to make out on small speakers.
- Add volume-compensated hard clipping and raise it slowly until the bass line becomes audible. It adds odd harmonics (e.g. one at 139 Hz for a low F sharp).
- Alternatively or in addition, add the harmonic overtone series to the sine: an octave, a fifth above that, and the next octave, at low levels.
- Scoop the low mid-range that the harmonics create with a bell cut, which also emphasizes the lows and makes the bass less honky.
- Low-pass the result to tame the upper harmonics and any fizz.
- To keep a subby, 'wumpy' character instead of grit, add soft triangle/sine-like layers two octaves up and four octaves up and set their level with the low-pass. A little saturation on top goes a long way.
- For a thinner, different distortion color, compress the sub with a very fast attack and fast release (multiband if available); low-pass afterwards to clean up the aliasing junk.
- If notes are still unclear, tilt the EQ to favor the top and reduce the sub, re-scoop a little and low-pass again. Check on phone/laptop speakers and on headphones.

### Parallel octave-down bass for a thin ambient stereo take: duplicate the mix, pitch it down an octave at the same tempo, low-pass it at ~100 Hz (12 dB/oct), high-pass the original at the same point (24 dB/oct), squash the copy with a limiter and blend it in quietly, checking phase correlation
Source: [Fix a Thin Mix: Easy Parallel Bass Trick for Ambient Music](https://www.youtube.com/watch?v=eDErfMlnh7c) · was `parallel-octave-down-bass-from-stereo-mix`
- Analyse the mix: find where the low end rolls off (e.g. steeply below ~100 Hz).
- Duplicate the track and pitch the copy down one octave while keeping the playback speed (warp/time-stretch). Energy at 100 Hz now appears at 50 Hz.
- Turn the copy well down, then low-pass it gently (12 dB/oct) at about the original's roll-off (~100 Hz).
- High-pass the original (24 dB/oct) at the same point so the two paths do not overlap.
- Check a phase-correlation meter around 100 Hz; adjust the crossover if correlation drops.
- Limit the copy aggressively (several dB of gain reduction, e.g. ~6-7 dB) so its dynamics are flattened, then set its level low and A/B on and off.

### Kick+bass punch workflow in four levels: (1) duck the bass to the kick, (2) split sub (<~100-120 Hz, mono, no unison) from mid-bass and duck the sub harder, (3) lock sub phase (fixed oscillator start phase, set by oscilloscope and blind A/B, then micro-delay alignment), (4) light bus glue on kick+bass: subtle subharmonic saturation, ~30 ms-attack glue compressor at 1-2 dB, soft clip
Source: [This Will Change How You Mix Kick And Bass FOREVER](https://www.youtube.com/watch?v=UrpnB5YlGL8) · was `kick-bass-four-level-lock`
- Mark bass notes that hit with the kick and those that overlap it. Check level and oscilloscope with kick solo vs kick+bass: overlapping notes make the combined peak swing.
- Level 1: duck the bass on every kick (sidechain compressor or volume shaper). Draw the duck shape by hand if the kick's exact shape is too long, so the bass sits in the pocket.
- Level 2: duplicate the bass into sub and mid-bass. High-pass the mid-bass at about 120 Hz (no fundamental there); low-pass the sub at the same point and turn its unison off so it is mono. Duck the sub fully on the kick and the mid-bass only a little. With one instrument only, use multiband ducking (below ~100 Hz ducked, above not), knowing the unison sub will still phase-cancel.
- Level 3a: on the sub oscillator set phase randomization to 0 so every note starts at the same point in the waveform. Overlay kick and sub on the oscilloscope.
- Level 3b: sweep the sub's fixed start phase while watching the summed waveform and listening; pick the setting where the sum is loudest and steadiest, confirming by blind A/B.
- Level 3c: if the sub's cycles are slightly offset from the kick's, add a tiny track delay (fractions of a ms) to the bass to line the waveforms up; blind A/B.
- Level 4: route kick and all bass layers to one bus. Add a small amount of low-end/subharmonic saturation (easy to overdo), then a glue compressor at about 30 ms attack for 1-2 dB gain reduction with make-up gain, then a soft clip. If more than ~2 dB is needed, fix earlier steps instead.

### Mono-compatible wide bass: strip the fundamental from a unison wavetable (FFT/harmonic editor), keep the wide upper harmonics with unison, then add a separate mono sine as the fundamental with phase-randomize at 0
Source: [How to make any "WIDE BASS" mono-compatible!](https://www.youtube.com/watch?v=5oW5Mb-3sF0) · was `wide-bass-remove-fundamental-add-mono-sine`
- Start from a saw (or similarly bright) wavetable. Optionally add a gentle low-pass so the raw tone is easier on the ears.
- Open the wavetable / FFT / harmonic editor. Identify the first harmonic (fundamental) and remove or zero it so the table is overtones only. Solo A/B: the tone should sound thinner and weaker.
- Enable unison on that weakened oscillator (e.g. 5 voices) with a small detune (source default ~0.25). This widens only the overtones.
- Enable a second oscillator as a pure sine at the same pitch. Leave its unison off. This sine is the new fundamental.
- Set the sine oscillator's phase-randomize / rand to 0 so every note starts at the same phase (stable for kick alignment). Do not zero rand on a normal full-spectrum unison Reese — that creates a sweeping laser artifact and still collapses in mono.
- A/B the patch in mono: the fundamental-stripped+sine version keeps power; a normal unison Reese pumps and thins. Optionally check an oscilloscope against the kick.

### Low end from one short transient kick + three band-focused sub layers in a ducking hierarchy (sub2 ducks to sub1; sub3 ducks to sub1 and sub2; all duck to a ghost kick), glued with tape saturation, 550 Hz mud cut, mono
Source: [Regent shows how to craft low end: 1 kick and 3 subs](https://www.youtube.com/watch?v=eG0401qU-Pw) · was `short-kick-three-sub-layers-hierarchical-ducking`
- Kick: keep it short so it leaves room for the subs. Compress lightly for level control, cut around 550 Hz, boost the lows a little, add overdrive in the mid-highs for crunch, a little drive, and make it mono.
- Create a muted ghost kick on every kick hit and use it as the sidechain key for all ducking (so the audible kick can change without breaking the ducking).
- Sub 1 (master sub): a sine-like sub sample. Remove mids and highs, dip the extreme lows below about 20 Hz, keep roughly 30–100 Hz with a slope after. Add overdrive, drive and tape-style compression for harmonic warmth, make it mono, duck it to the ghost kick, then a final low-pass around 130 Hz.
- Sub 2 (secondary): cut the sub tail from a bass-drum hit and program a denser, groovier rhythm. Same chain (mid/high cut, overdrive, drive, tape comp, mono), duck to the ghost kick AND to sub 1, add a little make-up gain, then low-pass.
- Sub 3 (warmth/flow): a long sustained sine sub from a generator. EQ it to focus a little higher, around 130 Hz, clearing room for the other subs. Duck it to the ghost kick, then to sub 1 and to sub 2, so it is lowest in the hierarchy.
- Sub group: cut around 550 Hz, give the sub band a small boost (the source says "around the 25 zone", which reads as about 25 Hz), and keep a little noise/grit if it adds colour. Optionally test a 100% wet tempo delay to find a better sub rhythm, then remove it if it doesn't help. Duck the whole group to the ghost kick with fast attack and a fairly short release so it stays punchy. Make it mono.
- Kick+sub bus: add tape saturation to glue kick and subs into one tight sound, cut around 550 Hz again after saturation, and make it mono.
- Listen to kick + subs alone: you should already hear a groove, with each sub covering a slightly different part of the low band. Adjust patterns before adding percussion.

### Classic house organ bass: unfiltered sine two octaves down for the sub, plus a square two octaves and a fifth above it (+7 st) through a key-tracked LP24 at 30 Hz with 50% envelope, mono, an optional ~8 ms noise transient, and bass-mono below 120 Hz
Source: [The one bass every producer should know how to make [Ableton Live tutorial]](https://www.youtube.com/watch?v=HnDS1YURJkE) · was `house-organ-bass-sine-sub-unfiltered-plus-square-fifth-two-octaves-up-lp24-keytrack`
- Osc 1: sine, octave -2, mixer at 0 dB, routed around the filter (filter bypassed for osc 1). A note played at A2 now sounds at A0, the bottom of the sub range.
- Osc 2: square, octave 0, detune/transpose +7 semitones, so it sits a perfect fifth and two octaves above osc 1. Mix it at about -3 dB.
- Give the whole filter to osc 2: 24 dB/oct low-pass, key tracking 100%, cutoff very low (about 30 Hz), envelope 1 to cutoff at 50%. Set envelope 1 sustain to about 75% and the voice mode to mono.
- For more top-end bite, raise the cutoff a little and balance by lowering osc 2. Stop before it just sounds like a square wave.
- Optional transient: route envelope 2 to noise gain at 100%, with sustain 0 and a very fast attack/decay (the source's burst falls from about 3.5 dB to nothing in about 7.7 ms). This adds bite without making the square louder.
- Variations: add shape to osc 1 or switch it to triangle for a few bridging harmonics; route envelope 2 to the filter with a slow attack for a flute-like tone. Finish with a bass-mono utility so everything under about 120 Hz stays mono while the top stays wide.

### Interval-aware kick + bass low end: pick bass notes that avoid semitone-adjacent clashes with the kick fundamental (move the bass up an octave), EQ out kick overtones that crowd the bass fundamental, saturate the kick so its harmonics land on octaves, then exciter and a mild transient expander to separate both in the mids
Source: [The SCIENCE of Mixing Perfect Kick and Bass](https://www.youtube.com/watch?v=27ewHn5SAiI) · was `kick-bass-interval-aware-low-end-saturate-octave-harmonic-exciter-transient`
- Find the kick's fundamental note (e.g. E1 = 41.2 Hz) with an analyser and note its main overtones (e.g. F#2).
- Check where bass notes land on kick hits. If a bass note is a semitone or tone from the kick fundamental in the same octave (e.g. kick E1, bass F1), move the bass up an octave (F2) or re-voice it so it isn't adjacent.
- If a kick overtone sits next to the bass fundamental (kick F#2 vs bass F2), cut that overtone on the kick with a narrow EQ bell.
- Add a saturator to the kick so new harmonics are multiples of its fundamental (e.g. E3 above E1). These are more musical and clash less with the bass than the original stray overtone.
- Put an exciter on kick and on bass to add higher-order harmonics, lifting both into the mids and high mids where notes are far apart and phase cancellation is minor.
- Add a mild transient expander to kick and bass to emphasise the overtones in the first ~50 ms (attack/decay).
- A/B the low end in solo and in the mix; listen for periodic beating (the binaural-beat-like wobble) on simultaneous hits.

### Punchy 808 from the source: start with a sine and set character with the 2nd and 3rd harmonic partials (additive/wavetable editor) before any distortion; add punch with a subtle envelope on coarse tune in unipolar mode so the dive ends exactly on the note; design in the key where it sounds best (not forced to C); shape the decay curve (concave = kick-like and dynamic, convex = long sustained 808); add filter drive or tube warp, an FM-from-sine layer at ratio 0.5 (bubbly) or higher (metallic) with its own short envelope for a transient, two soft clippers in series and a limiter; print it and trim/fade to a zero crossing
Source: [Unlock Punchy Bass in Serum | Mixing Trick for ANY DAW](https://www.youtube.com/watch?v=Pf0at7zMSDw) · was `punchy-808-2nd-3rd-harmonic-partials-subtle-unipolar-coarse-pitch-dive-convex-decay-fm-ratio-half-transient-two-stage-softclip-zero-cross-print`
- Initialise a patch to a sine; play the bass line an octave down.
- Open the harmonic/partials editor and raise or lower the 2nd and 3rd harmonics until the 808 has the wanted character (bubbly vs round).
- Assign a mod envelope (sustain 0, short decay) to coarse tune, with a gentle curve and small amount; set the routing unipolar so the dive ends exactly on the played note.
- Pick the key where the 808 sounds best and design there, then print in that key.
- Shape the amp decay curve: concave for a dynamic kick-like 808, convex for a long sustained one; adjust sustain curve so the tail rings out naturally.
- Add saturation: filter drive or a tube warp/distortion mode (one stage at a time), matching level when comparing.
- Optional transient: enable an FM-from-sine source at ratio 0.5 (lower = bubbly, higher = metallic) with its own short envelope on FM amount, then low-pass to tame highs.
- Chain two soft clippers (post-gain of the first drives the second), a light EQ and a limiter with saturation off to square off the peak.
- Print/record it, fade out the tail, and set any loop or edit points on zero crossings so it doesn't click; save at 32-bit stereo.

### Punchy, audible bass in a full mix: filter-envelope punch on the attack, a high-passed parallel distorted duplicate faded up only until just audible, a kick-keyed dynamic EQ dip at the kick fundamental instead of full sidechain ducking, a low/top split where only the top is saturated and given a short reverb, multiband distortion per band, and a fixed in-key ring-mod tone at low mix
Source: [10 Must-Know Tricks for Punchy Bass](https://www.youtube.com/watch?v=W7EK9Y7io88) · was `punchy-bass-in-mix-filter-env-punch-hp-parallel-distortion-just-audible-kick-keyed-dynamic-eq-dip-split-top-saturate-short-reverb-in-key-ring-mod-tone`
- Start from a sine bass; add harmonics so it survives the mix: blend in triangle (softer) or square (brighter, more aggressive), or saturate/drive the sine; low-pass to shave the harshest highs. Watch a spectrum analyser for added harmonic lines.
- Punch: route a filter envelope with a very short attack/decay (fast peak, ours ~5-40 ms decay) to cutoff so each note opens and quickly closes the filter.
- Parallel harmonic distortion: duplicate the bass; on the copy add a saturator at the end with drive ~5-7 dB (custom waveshape or hard clip, output not exceeding 0 dB).
- High-pass the copy to remove all lows (ours ~150-250 Hz); optionally low-pass the original at the same point so the two don't overlap.
- Mute nothing: set the copy fully down, listen to the original, then raise the copy until it is just audible; bump slightly for laptop/phone playback. A/B on and off in the full mix.
- Kick/bass clash: put an envelope follower on the kick (min 50% = EQ zero line, max 0% = full cut). Find the kick fundamental range on an analyser (example 41-190 Hz) and take its centre (~79 Hz).
- On the bass, enable one EQ band at that centre, map its gain to the follower, dial Q (wider/narrower) and depth to taste; disable neighbouring bands.
- Split rack: group the bass, duplicate into 'bottom' (EQ keeps lows only, untouched) and 'top' (EQ keeps mids+highs).
- On the top chain: saturator BEFORE the band EQ, drive up with hard clip; then a short reverb after the saturator (decay just under 1 s), mix raised to taste.
- Multiband distortion (optional): distort low/mid/high bands separately with their own amount and bias; use a different curve on highs (e.g. diode clip, softened); limit the output so level stays steady.
- In-key ring-mod tone: pick a note that works as a pedal over the key (example G minor -> E). Convert to Hz with a note-frequency chart (E3 = 164.81 -> 165 Hz; A3 = 220 Hz), set the ring modulator frequency to it and bring mix down to ~45%.
- If the loop needs two ring-mod notes, switch frequency only at fixed loop points (example 165 Hz first half, 220 Hz second half) as step automation.
- Section contrast: for a B section use a comb-filter or notch+LP filter type on the bass (hollow tone) at a fixed setting, or chop a same-key bass sample (repitched by whole semitones, EQ-matched to the main bass, faded) into a gap as a fill.
- Final bus: keep the bass mono below ~120 Hz (ours) and add a safety limiter.

### Two-layer bass built sub-first: chord-root notes, a square through a closed low-pass opened by a filter envelope, tuned to 40-60 Hz, then a unison high layer with the same envelope
Source: [The Key To HUGE Bass Every time (EDM Tutorial)](https://www.youtube.com/watch?v=FA2iwomjy8M) · was `two-layer-bass-sub-first-chord-roots-closed-filter-env-pluck-then-unison-high-layer`
- Copy the chords and keep only the lowest note of each chord as the bass line on the sub track.
- Sub: initialise a synth, square wave, low-pass filter fully closed, filter envelope routed to cutoff at full depth, sustain turned down.
- With an analyser open, transpose the sub line by octaves until its strongest energy is 40-60 Hz (source: it started at 100-200 Hz, moved down two octaves then up one); move individual notes down where it helps; open the filter slightly to add warmth/harmonics.
- High layer: a second synth, square with unison, low-pass + the same full-depth filter envelope and low sustain (plucked bass); transpose to taste.
- Open the high layer's filter a little to show more harmonics and low-cut it so it does not overlap the sub.

### Build punchy distorted bass with a 150 Hz clean-sub / distorted-top crossover rack and harmonic-swapped call-and-response layers
Source: [How to Make Distorted Basses like STVSH (Serum 2 Tutorial)](https://www.youtube.com/watch?v=SibQOU0hInA) · was `sub-crossover-distorted-bass-harmonic-call-response`
- Initialize a sine wavetable and add a targeted upper harmonic in the harmonic editor (e.g. 18th harmonic at ~35%), add subtle level LFO (up to ~24%) plus a quiet noise layer and an envelope-mode LFO modulating the filter.
- Inside the synth FX chain, add subtle stereo dimension/chorus, stack overdrive (high mix ~87-98%) to generate rich harmonics, and shape with an EQ dipping around 200 Hz and boosting around 1 kHz.
- Insert a two-chain parallel effect rack after the synth: on the Sub chain, low-pass at 150 Hz and leave undistorted; on the No-Sub (Top) chain, high-pass at 150 Hz and process with amp + saturator.
- For call-and-response variations, duplicate the patch and swap the selected upper harmonic (e.g. pull down harmonic 22 and raise harmonic 17) while modulating overdrive drive slightly (~19%) with the trigger-mode LFO.
- Layer thin harmonic response basses (high-passed below ~300 Hz, boosted around 3 kHz or 12 kHz for presence/air) over a dedicated direct-out sub layer, optionally automating sub LFO rate (e.g. 1/8 to 1/8 triplets).
- On the response-bass group bus, apply a matching Sub / No-Sub split where the No-Sub chain gets saturator, glue compression, multiband compression (OTT-style), and a ~10 kHz top boost, with sidechain enabled on the drop bus.

### Punchy synth bass: one pluck envelope drives amp, resonant filter and oscillator-2 phase distortion, with a +7 semitone phase-distorted second oscillator
Source: [Create a punchy synth bass patch – Synth Masterclass](https://www.youtube.com/watch?v=DG8mZi4mlUM) · was `punchy-bass-shared-envelope-filter-and-phase-distortion-fifth-osc`
- Initialize the synth and switch off any delay/FX so you start from the default sine.
- On oscillator 1, raise phase distortion fully (demo: 100) so the sine becomes a bright sawtooth.
- Thicken oscillator 1 slightly with a stacked/fractal saw mode at a very small amount (demo: sawtooth fractalize at 0.08).
- Insert a gentle one-pole (6 dB/oct) low-pass filter between the oscillators and the amplifier (reroute osc 1 output into the filter input, filter output to the amp).
- Route oscillator 2 into the same filter, tune it +7 semitones, apply phase distortion around 60% (demo: 61), and lower its level to about a third (demo: 35).
- Set the amp envelope (envelope 1) percussive: attack 0, decay 36, sustain 0, release 30 (demo scale) so notes are short.
- Patch envelope 1 to the filter cutoff modulation at a strong amount (demo: 116); set filter gain up (demo: 40), cutoff to 0 (closed) and resonance to about 49.
- Patch envelope 1 a second time to oscillator 2's phase-distortion modulation amount (demo: 60) so the fifth oscillator's brightness also snaps on the attack.

### Classic FM house bass from scratch: octave-split operator tuning, a detuned half-sine attack operator, strong feedback on the main modulator, and phase inversion of the last operators
Source: [How To Create The Most Famous House Bass Ever - Lately Bass / Solid Bass Tutorial](https://www.youtube.com/watch?v=i5beLtKguRE) · was `fm-feedback-operator-bass-half-sine-phase-invert-velocity`
- Study feedback first: on a single sine operator (ratio 1), raise feedback; it adds saw-like overtones, and at very high feedback becomes noisy. With an envelope on that operator, falling level also reduces self-modulation, behaving somewhat like a filter.
- Pick an algorithm where the output carrier is modulated by a modulator that has feedback, which is modulated by another modulator, optionally with one more modulator feeding in (a 3-operator version also works). Turn off the synth filter if not needed.
- Tune the lower operator pair one octave below the upper pair (ratios 0.5 vs 1, or 1 vs 2).
- Use sine waves for the operators, but give the attack operator a half-sine wave; if unavailable, draw a user wave with the first three harmonics (fundamental a bit quieter, then rising) followed by every other harmonic. Give it a slightly sharper, shorter envelope and slight detune (a few cents).
- Set rough envelopes: carrier and lower operators relatively snappy; give the main feedback modulator some sustain. Set levels: carrier full, the middle operators a bit quieter, the feedback modulator louder than those middle operators.
- Turn up feedback on the main modulator until the tone gains the characteristic brightness/edge; fine-tune envelopes and levels, since small changes have a big impact.
- Adjust the phase of the last operators: moving phase to the inverted position (e.g. 50%, still a zero crossing but flipped) or using an invert option gets noticeably closer to the target character.
- Optional: add a small, slow LFO on pitch for minor movement; ensure velocity controls operator levels so low velocity is darker/muffled and high velocity brighter and spikier.

### Dual-oscillator crossover spectral-smear wide bass, attack-offset pluck bass, and pitch-envelope 808
Source: [Vital BASS Sound Design: 808s, Plucks, Growls and Sub Bass](https://www.youtube.com/watch?v=9Ba2boGeznQ) · was `dual-oscillator-crossover-spectral-smear-wide-bass-and-pluck-kick-fit`
- Initialize a mono bass foundation: set voices to 1, set oscillator phase and phase randomization to 0, pitch Oscillator 1 down 1–2 octaves (sine for sub/808; sawtooth or multi-saw for pluck/growl), and add a touch of amp attack and release to eliminate clicks.
- For a punchy pluck bass that fits a short kick without heavy sidechaining: route Oscillator 1 (-12 st sawtooth, optionally blended with square) to a 24 dB/oct low-pass filter, map a steep-curve Envelope 2 to filter cutoff, nudge envelope attack slightly forward so the kick transient clears naturally, and layer Oscillator 2 (+12 st, 5–6 unison voices, ~10% detune, phase 0, low level) into the same filter for subtle width.
- For an 808 variant: shape amp sustain from short kick-like decay to long modern sustain, build a steep triangular Envelope 2 and map it to global voice pitch/transpose for the initial knock/thump, enable legato + glide for note slides, and drive inline or parallel tube/soft-clip saturation.
- For a wide crossover growl/hybrid bass: load a rich multi-saw wavetable on Oscillator 1 (-12 st) routed to Filter 1 (low-pass removing fizz) and on Oscillator 2 (0 st, ~10 unison voices, 8–10% detune, lower level) routed to Filter 2 (high-pass removing sub) so low weight and top width cross over cleanly.
- Enable spectral smear on both crossover oscillators and route two independent random modulators subtly to each oscillator's smear amount so harmonics morph organically without wobbling fundamental pitch.
- Finish the FX chain: add subtle chorus (low mix) for glue/width, high-pass-filtered reverb (low end cut) for depth, soft-clip distortion for bite, single-band compression for dynamic control, and an optional post-FX low-pass filter to sweep the patch from aggressive growl to dark/sinister texture.

### Stabby pulsating bass: envelope-gated sub, synced saw and bent triangle through an envelope-swept 24 dB band-pass, mono legato, distortion and top boost
Source: [How to Make a Stabby Bass in Vital](https://www.youtube.com/watch?v=46sVfGKzKUo) · was `stabby-pulsating-bass-envelope-gated-sub-sync-saw-bend-triangle-bandpass-envelope-mono-legato`
- Set oscillators 1-3 to basic shapes; drop osc 1 one octave. Set osc 2 to saw and osc 3 to triangle.
- Lower osc 2 by one octave (-12) and osc 3 by two octaves (-24).
- Adjust sync on the saw and bend on the triangle to taste; these can be automated later for movement.
- Turn the sub (osc 1) level down and use the envelope to modulate its level so it comes in with each note. Add a little release.
- Turn on a slight amount of noise. Route osc 2, osc 3 and noise through the filter, but not osc 1.
- Set the filter to 24 dB band-pass, bring cutoff down, and modulate cutoff with the envelope.
- Add distortion for pop; set voices to one and enable legato to avoid clicking when notes overlap.
- Boost the top with an EQ high band; add a little chorus (several voices, low mix).
- Optionally automate bend and sync for movement; add reverb with the lows removed.
