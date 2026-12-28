# Generative ambient: drones, wind, sparkle layers and self-playing soundscapes

Goal: Build self-playing ambient pieces: noise beds and generative wind, tonic drones and PW drones, Eno-style sine pads, probability-gated seeded loops, follow-action clip pools, random-modulated loop voices, high-end sparkle layers and three-layer starters.

**Theory:** Generative music = rules + controlled randomness. Loops of different lengths and probabilities rarely line up, so the piece evolves; a tonic drone keeps everything in key.

**Hear it:** `sample-lab/theory/granular_cloud.py`

## Workflow
1. Foundation: reverbed noise bed or generative wind (3 filtered noises with slow LFOs) plus a tonic drone.
2. Pad: Eno-style sines (0/12/19 st) with slow cross-modulation, steady pitch.
3. Loops: several scale-locked note loops with different lengths and per-note probability; fixed seed.
4. Clip pools/follow actions: weighted random choice of next clip including silence clips.
5. Sparkle: random high scale notes + air noise, low level.
6. Mix: each layer its own range; long reverb; slow autopan.
7. Hear the theory: run `/home/box/audio-tools/bin/python sample-lab/theory/granular_cloud.py` from the repo root and compare the sections; reuse its functions as a starting point for renders.

## Source techniques (merged, numbers kept)

### Three-layer ambient starter in about 30 minutes: a slow-envelope wavetable pad with a 4-bar bipolar position LFO and random cutoff drift, a saw-plus-sine bass pad through a 24 dB low-pass, and a sustain-less detail voice whose filter is stepped by a sample-and-hold style modulator into heavy delay and reverb, all composed by frequency region
Source: [30 min Ambient Track for Beginners - Get Inspired & Find Your Sound](https://www.youtube.com/watch?v=CRWBHFIikqc) · was `ambient-three-layer-starter-slow-env-wt-pad-bipolar-4-bar-wt-lfo-random-cutoff-unfiltered-panned-osc-b-sub-saw-sine-bass-pad-24db-sustainless-stepped-filter-detail-voice`
- Set tempo to about 75 BPM and pick one minor key; set a 32-bar loop.
- Pad amp envelope: attack about 4 s (3-5 s range), decay about 4 s, sustain a couple of dB down, long release. Gain-stage the synth output down.
- Load a soft wavetable in osc A, set 5 unison voices and adjust detune between wild (wide) and tight. Modulate wavetable position with an LFO synced to 4 bars in bipolar mode.
- Turn on a low-pass filter and find the sweet spot where partials just peek out; put a random/chaos modulator on cutoff and lower its depth in the mod matrix.
- Send the pad to a dotted-eighth dual delay and a very long reverb (about 55 s decay, 100% wet on its return track).
- Add a sub osc one octave down at low level. Add osc B with a second wavetable bypassing the filter at low level, and auto-pan it with a 2-bar LFO (optionally its own bipolar WT-position LFO).
- In a 32-bar MIDI clip, place a minimal chord shape and only a few slow sustained notes; then lower the pad cutoff slightly and let the reverb open it.
- Bass pad: new instance, saw through a 24 dB/oct low-pass, faster envelope with some decay, add a sine (or sine sub) layer and a touch of reverb; write one long root note.
- Detail voice: attack-decay envelope with sustain at zero, 24 dB low-pass with cutoff stepped by a slow sample-and-hold/step modulator; send heavily to delay and reverb; write a few sparse notes.
- Check the master spectrum: confirm pad, bass pad and detail voice occupy different frequency regions; adjust levels or filters where they collide.

### Planetarium / Eno-style ambient space pad on any synth: sines at 0, +12 and +19 semitones, a triangle sub, two slow free-running smooth-random LFOs that modulate each other's rate and are mixed on every target, low-sustain amp envelope, gentle filter, and LFO-moved reverb/delay mix
Source: [How to make an ambient space pad in any synth.  Sound Design Tutorial 1](https://www.youtube.com/watch?v=Oq5TCAKw64Y) · was `eno-space-pad-sines-0-12-19-st-triangle-sub-cross-modulated-smooth-random-free-lfos-mixed-per-target-modulated-fx-mix`
- Init the patch and set the oscillators to sine waves: osc 1 at 0 st, osc 2 at +12 st (one octave), osc 3 at +19 st (an octave and a fifth).
- Set up two LFOs: rate in Hz (not tempo-synced) and very slow, smooth-random shape (random but gliding, not stepped), free-running so they do not restart on each key, bipolar.
- Cross-modulate the LFOs: send a small amount of LFO 3 to the rate of LFO 2, and of LFO 2 to the rate of LFO 3.
- Modulate the level of the +12 osc with LFO 3 and the +19 osc with LFO 2, plus a smaller amount on osc 1 (the root should move least). On every target, mix a bit of both LFOs, sometimes inverted.
- Add a sub oscillator one octave down using a triangle wave (square is too buzzy with sines). Add a trace of noise (pink, white or blue) for high-end character, barely audible.
- Amp envelope: long attack, long decay, sustain lowered (sloping down), long release.
- Low-pass filter for roundness with low resonance. Move cutoff only slightly with the LFOs.
- Effects: a big cathedral-type reverb and a delay. Put both LFOs, mixed, on reverb dry/wet, delay dry/wet and delay feedback, but not on delay time. Low-cut the effects returns to avoid mud.
- Turn on unison on the oscillators (several voices) with only slight LFO movement, then stop adding things. Save the patch, take a 5-15 minute break and come back for small balance tweaks.
- Optional: add shimmer reverb tuned to +7 st (a fifth) instead of the default octave, with its mix moved slowly in and out.
- Optional: add a low-level consistent noise bed (rain, metallic flow, forest) through a slow, subtle band-pass in parallel with the main filter. Add slow LFO on overall volume and pan, plus small EQ dips on any resonant buildup (not many narrow cuts, which cause a comb-filter effect).

### Self-running generative ambient soundscape built from per-layer clip pools that pick their next clip by weighted chance (about 50/50 repeat vs jump, with silent and sparse clips to weight density), over a reverbed noise/field-recording foundation, a tonic drone and a root bass note at random intervals, with sample-and-hold auto-pan on random one-shot FX and weighted-probability quantized note sequences
Source: [Creating Generative Ambient Soundscapes with Ableton Live & Pigments (Tutorial)](https://www.youtube.com/watch?v=fjO8HIZzhZs) · was `follow-action-clip-pool-generative-soundscape-reverbed-noise-foundation-tonic-drone-random-interval-root-bass-weighted-repeat-or-jump-silence-clips-sh-autopan-fx-weighted-note-probability-quantized-sequence`
- Create the foundation: a field-recording or noise track through a lot of reverb, plus a granular noise layer with its playheads/position modulated.
- Add a drone pad on the tonic chord and route several slow modulators (LFOs, random) to its macros.
- Add a simple FM bass with a little chorus that plays the root note at random intervals.
- For each track, build a pool of clips: varied patterns, sparser and busier ones, and at least one clip of pure silence.
- Turn on a follow action for every clip: after it finishes, repeat itself or jump to another clip in the pool; set the probability slider (about 50/50 to start) and weight it by clip content.
- Random one-shots: feed one MIDI note through a random-pitch MIDI effect into a drum rack/sampler holding your FX one-shots; on that FX track add an auto-pan whose LFO is sample-and-hold.
- In clips, set per-note chance (probability) and a velocity range; map velocity to a synth parameter so dynamics also change timbre.
- Inside the synth, run three independent sample-and-hold modulators on different parameters; for melodic voices use a repeating random (Turing-style) sequence on coarse pitch quantized to the minor scale, or a step sequencer with weighted note probabilities (root high, other notes medium/low).
- Let the set run for a while, record it, then cut out the passages you like for a later track or reuse the designed sounds.

### Generative 'noodle' wind with no MIDI: one noise source into three parallel filters (slow-swept LP, high resonant BP whistle, mid SVF BP), slightly different free-running sine LFOs with light LFO cross-mod, and an LFO-modulated three-VCA mixer
Source: [DevOcean Modular - Create A Wind Noodle Patch From Scratch #modularsynth  #sounddesign  #synthesiser](https://www.youtube.com/watch?v=_6mEzWHoxKo) · was `generative-wind-noise-three-filters-slow-lfos-lfo-modulated-vca-mix`
- Start a patch with output, a gain mixer and an EQ (disconnected). Add a white-noise oscillator at low volume, with a little extra gain on the noise module.
- Channel 1: noise → low-pass, fairly closed. Add a very slow free-running sine LFO (no MIDI, no retrigger) to its cutoff, slowed further if needed.
- Channel 2: same noise → band-pass (RBJ-type) set very high, resonance pulled way up but not to a tone, to make a resonating whistle. Add its own slow LFO.
- Channel 3: same noise → state-variable band-pass in the middle range, a mellower flavour, with its own slow LFO.
- Make all three LFO rates slightly different, still very slow, and let one LFO modulate another 'just a touch'.
- Mix the three channels in a 3-input mixer with per-channel modulation inputs (each channel = a VCA), in attenuation mode, bipolar depth set in the correct direction. Drive each modulation input with its own slow sine LFO at a different speed, positioned in the middle so channels go in and out but don't disappear.
- Add a bracket (low/high-cut) EQ to tame the bed, then a big wash reverb. Save it as a patch, then explore by changing LFO rates and shapes on both filters and mixers.

### Endless ambient texture from one looping MIDI clip: seeded random notes in a gap-free scale, per-note chance below 50%, randomised velocity/humanise, slow sine pad, scale-degree fifth chording and stereo/granular/reverb chain
Source: [The Secret to Endless Ambient Textures in Ableton Live](https://www.youtube.com/watch?v=U1t3ELd1LDI) · was `probability-gated-seeded-scale-loop-endless-ambient-sine-pad`
- Create a looping MIDI clip and set its scale (e.g. C minor, then switch to major pentatonic or Dorian; scales without half steps suit generative work). Use fit-to-scale after any scale change.
- Generate seeded random notes: set density, pitch register around 2–3 (mid range rather than 0–1), longer durations for smooth pad-like notes, and the number of voices.
- Randomise velocities and add deviation/humanise so timing and dynamics wiggle off the grid.
- Select all notes and set chance (play probability) to about 50%, then randomise it so some notes play ~90% and others ~15%. With many voices/density keep chance below 50% or even 30%. Re-apply after regenerating.
- Sound: simple sine pad (second oscillator off), attack just over 1 s, release ~6 s, extra voices for overlaps.
- Add a chord/interval effect before the synth in scale mode with a scale degree of 4 (perfect fifth), so every triggered note becomes a power-fifth.
- Effects: stereo doubler, parallel echo, a stereo pitch-loop/micro-delay for randomised stereo, granular delay (raise spray, lower frequency) for glitchy texture, then a long-decay reverb.

### Random-modulator soundscape loop: resampled-chord drone with one random modulator on each voice's start position and pan, randomly shortened arp-driven drums, a randomly retimed delay with a +12 st pitch shifter and stepped grain size in its feedback, and a step-scanned vocal sampler
Source: [Deconstructing a Textural Soundscape | Creative Sprint #5 Breakdown](https://www.youtube.com/watch?v=uEI2Ytxn7iI) · was `random-modulator-soundscape-loop-voice-playhead-pan-random-delay-octave-feedback`
- Resample a plucked chord into a sampler and set it up to sustain as a drone. Add one random modulator and map it to both sample playhead/start and pan.
- Process the drone through a standard delay in parallel with a convolution reverb.
- Drums at slow tempo: half-note hits from a drum machine with two samples (mallet, brush) driven by an arpeggiator. Add a random modulator that shortens the arp length by up to −12 steps (16 down to 4).
- Send drums to a delay: random modulator with smoothing on delay time in beats (about 1 to 8), a pitch shifter at +12 semitones inside the feedback loop, and a step modulator on the shifter's grain size.
- Add a background drone layer (e.g. a pad preset with longer envelope/filter and chorus) playing the same chords lower, plus an optional texture drone into a big reverb with modulated warp, kept low in the mix.
- Vocal layer: vocal loop in a sampler fed by an 8-step arp with transposition. Use a 16-step modulator to set a different playhead start per step, a slow LFO on a band-pass frequency, and a random modulator on pan.
- Vocal FX: distortion preset whose saturation macro is stepped through 16 values, then a delay with reverse blur.

### Scale-locked high-end atmosphere layer: sporadic random note 'sprays' (sine-like and brighter 'glass' voices) above ~3 kHz with a gravity/rate control, plus pitch-locked air and dust noise layers on random-drift LFO levels and a long reverb
Source: [Airglow Walkthrough: A High-End Atmosphere Instrument for Ambient Music](https://www.youtube.com/watch?v=LeChNmmtNsM) · was `scale-locked-high-end-sparkle-layer-random-notes-air-dust-noise`
- Analyse a reference ambient track's spectrum: note the active, sporadic, pitch-locked detail between ~3 kHz and 20 kHz.
- Set the key/scale lock to the track (e.g. B minor pentatonic) and trigger the generator; random notes from the scale are sprayed out.
- Slow it down with the gravity/rate control so notes arrive slowly; raise the reverb ('glow') amount for long trails. Alternatively switch to tempo sync and choose intervals from 1/16 up to 16 bars.
- Blend the two tonal voices: spray (standard sine-like tones) and glass (sharper, buzzier shine), each with a tone control and different patterns, so they don't fire together.
- Add the air layer (white noise that 'blows in the distance') and modulate its level with an LFO (e.g. smooth random drift) so it comes and goes. Add the dust layer (sand-scatter-like noise) the same way with the second LFO.
- Pitch-lock the noise layers: air follows spray's note pattern and dust follows glass, so the noise gains tonality in key.
- Shape the reverb (size, decay, tone, mix, pre-delay, diffusion, modulation/chorus), use the output limiter and +6 dB make-up if quiet. Optionally drive pitches from a glacially slow generative MIDI pattern. Then confirm on the full-mix spectrum that the high end is filled.

### Generative ambient pad from a MIDI FX chain: chord → arp → random → scale-quantize last, uneven loop lengths, send-return FX as blendable layers, slow LFOs on send/filter/gain
Source: [Making INFINITE Ambient Pads Like The 1975 (Ableton Sound Design Tutorial)](https://www.youtube.com/watch?v=4Dub1HigXtU) · was `generative-midi-chord-arp-random-scale-quantize-pad`
- Pick sources by texture and octave: e.g. dusty mid felt/piano for midrange, brighter guitar or glass for highs, optional soft bass for lows. Plan the pad like a mini arrangement so layers occupy different ranges.
- Build the MIDI FX chain on a MIDI track feeding the mid source: (1) chord/interval generator (e.g. major-7 from a single held note), (2) arpeggiator (rate/gate sets the pad 'timbre' of motion), (3) random/chance pitch module, (4) scale quantizer LAST locked to key/scale.
- Bias the scale map toward root and fifth for cleaner pads (example probabilities from source: ~1/3 low root, ~1/6 high octave root, ~5/12 fifth, ~1/12 major second). Raise random chance toward 100% for freer pads, or lower it to stay closer to played notes.
- Record or clip several generative passes at uneven lengths (5-bar, 7-bar, ~18-bar) on different layers/textures. Multiply them out so overlaps are intentional and never a clean 4-bar stack.
- Route interesting FX (granular octave-up, cloud/plate reverb, creative delay) via sends that return to dedicated audio tracks — treat each return as a blendable instrument, optionally re-send into a shared room reverb. Optional: send a return back into itself for controlled feedback.
- Map slow free-running LFOs to: send amount into the octave-up/granular return (with a non-zero floor so it never fully disappears), high-pass cutoff, source tone/color macros, and a utility gain on the bass layer (~0–50% depth) so low end breathes in and out over long stretches. Offset LFO phases so moves duck past each other. Optional nested LFO: one LFO modulates pitch-shift depth of a reverb send (0%→tiny %) for intermittent flutter.
- Render a long unique stem (or save the rack/template). Swap source instrument, reverb flavor, or scale (e.g. major vs major-pentatonic) to mint new pads from the same chain.

### Looper drone clips: a plain sine into a gain/utility device, a long low-cut reverb at 70% wet and a one-bar looper; overdub single notes and clusters by easing the gain up and down, save each loop as a clip, build four chord-cluster clips, map one fader per clip (capped at 0 dB) to fade them in and out live through a group with an 8 s reverb, ping-pong delay, tape colour and glue compression, then commit by resampling
Source: [How to Make Lazy Ambient Music in Session View](https://www.youtube.com/watch?v=NZJ9bvuyII4) · was `looper-drone-clips-sine-utility-fade-overdub-clusters-faders-capped-0db-group-8s-verb-pingpong-resample-commit`
- Chain: sine synth -> gain/utility -> reverb (long decay, low cut, 70% wet) -> one-bar looper. Map the gain to a knob.
- Start the looper recording, hold a note and ease the gain up then down, then let the loop play.
- Audition and overdub more notes in the same way, mixing low single notes, fifths (e.g. F1+C2) and close clusters (e.g. G3+Ab3+Bb3).
- Drag the loop into a clip slot, clear the looper (same length) and build the next clip; make about four.
- Put the clip tracks in a group; map one fader per track with the maximum capped at 0 dB.
- On the group: reverb ~8 s decay, low cut, 50% wet; ping-pong delay unsynced, 50% wet, ~70% feedback; gentle tape colour with hum and noise low; glue compressor.
- Add an optional field recording track.
- Resample the group to a new audio track and record a live take while fading clips in and out; commit to it rather than editing afterwards.

### Evolving ambient bed from a captured micro-loop: two parallel band-pass lanes swept by unsynchronised slow LFOs, delays on each lane, an octave-down lane, all summed into a bus with a very slow, also unsynchronised auto-pan
Source: [The Joy of Recording Episode 1: Evolving Ambient Textures](https://www.youtube.com/watch?v=haZ6byjMpOk) · was `async-dual-bandpass-sweep-micro-loop-texture-parallel-delays-octave-down-lane-slow-autopan-bus`
- Capture a small loop of played material in a micro-looper or sampler as the source nugget.
- Send it to two parallel lanes (side by side, not one into the other), each with a narrow band-pass filter that passes only a small wedge of the spectrum.
- Sweep each band-pass slowly up and down the spectrum with its own free-running LFO at a different, unsynchronised rate.
- Put a delay on each lane; on one lane also add an octave-down effect to extend the range downward.
- Route both lanes into a third bus with a very slow auto-pan whose rate is unrelated to both filter LFOs; add reverb.
- Render a long take and use it as an ambient piece or as a bed to play grooves and melodies over.

### Seamless soundscape loop with no audible cut at the seam: set the loop length first with an empty (silent) counted loop, then overdub wet-only long-reverb drone layers on top, so the length comes from the count, not from guessing where an ethereal sound starts and ends
Source: [The Empty Loop Technique (how to make seamless soundscapes loops)](https://www.youtube.com/watch?v=2faaqrLjTs8) · was `empty-loop-seamless-drone-loop-record-silent-counted-loop-first-then-overdub-wet-only-reverb-drone-no-seam-gap`
- Set the drone: route the source into a very long reverb with the dry signal removed (100% wet).
- Record an empty loop: keep counting the tempo (play muted or at zero volume) and close the loop on the count, e.g. after 4 bars of 4. In a DAW, just create a fixed-length bar-locked loop clip.
- Overdub (stack) the wet drone onto the empty loop, entering whenever you like at roughly the same tempo.
- Listen through several cycles for any cut or gap at the loop point; if none, continue overdubbing more ambient layers on top.

### De-sequence a static ambient loop so it never repeats the same way: split each layer (pad, guitar/lead, field recording) into sections that fade in and out at irregular, non-aligned points; add a found-sound bed resampled through a frequency shifter with feedback while sweeping the shift; drop the most rhythmic layer for a while and reintroduce it as single notes placed by ear; ride the wall-of-sound fader so the dense layer comes and goes; extra texture via a wet-only send (reverb, chorus, delay, octave-up shifter) and barely-audible gated voice fragments
Source: [how to MAKE your AMBIENT LOOPS SHINE (from snoozefest to absolute ambient bangers)](https://www.youtube.com/watch?v=CEKBMJHj-V4) · was `ambient-loop-de-sequencing-elements-appear-and-disappear-irregular-placement-frequency-shifter-feedback-found-sound-bed-faded-sections-wall-of-sound-rides-wet-only-guitar-send`
- Collect background/found sounds (own field recordings or synthesized noise), stretch them, cut into small bits and arrange them loosely in rhythm.
- Resample the bed through a frequency shifter with some feedback while slowly changing the shift; record the result and low-pass it (ours: <= 6 kHz).
- Mute the most rhythmic layer (guitar/lead) for now; split the bed into short sections, fade each in and out, pitch it down, carve out unneeded parts.
- Split the original field recording into sections that enter and leave where the bed is thin; add delay to it.
- Stretch the guitar/lead, split into sections, and place single notes by ear at irregular points rather than on a fixed repeat.
- Make a wet-only send with reverb, chorus, delay and an octave-up pitch shifter for the guitar; optional spectral 'sand' effect high frequency, small offset, ~30% mix.
- Automate the dense pad (wall of sound) volume so it comes and goes at chosen points, using long ramps.
- Optional: voice/speech fragments heavily granulated with a spectral gate so they barely pop in and out.
- Render and A/B against the original loop; check no two 8-bar windows have the same layer set.

### Detailed scene ambience bed for an ambient/cinematic track: static bed layers (wind, distant insects, soft birds) that never move in level, panned point-source layers pushed back with reverb + high cut, a volume-automated low wind roar, a reverb/delay-spaced single distant call, and one barely audible climate cue
Source: [How To Create Detailed Ambiance Beds In Games & Films](https://www.youtube.com/watch?v=8KqTkXQRnbs) · was `scene-ambience-bed-static-beds-plus-panned-point-sources-distance-push-automated-low-wind-roar-subtle-climate-cue`
- Scene brief: answer place / type of forest (coniferous, deciduous, tropical) / water nearby / time of day / era / temperature / wildlife; list obvious sounds, then extra sounds that would plausibly be there.
- Classify each sound: static ambience (wind, traffic, flowing water, trees, room tone; not tied to an object, level does not change with position) vs point source (object-tied, panable, louder when closer).
- Static beds, wide stereo: wind, distant insects and soft birds filling the stereo channels at a constant level.
- Static beds, centre: more mid-range wind and grass movement (in stereo: a narrower/mono-ish layer; in 5.1: centre/mono channels). Optional rear/surround: one very static mid-range wind plus grass movement just to fill the surrounds.
- Point source at distance: place it, add reverb, pull the level down to push it back, pan to its side, take some high frequencies out (low-pass/high shelf).
- Large moving object (e.g. a tree): its own tracks for leaves/branches, a little reverb, panned mostly hard to its side, plus the gust of wind that moves it; less detail for objects farther back.
- Add a separate low wind roar as a stereo layer and heavily automate its volume (swells/gusts) so it 'shakes' the trees.
- Life layer: a generic stereo bird track, plus one single distant call (source: a crow) panned to one side with a lot of reverb and a fair amount of delay for a sense of space.
- Climate cue: one small sound that conveys temperature (source: a grasshopper for a warm day) panned slightly mid-left, kept barely audible; for us use a sustained, non-clicking insect hiss/tone.
- Play 15+ s uninterrupted under the music; mute layers one at a time to confirm each adds something and nothing pulls focus.

### Seamless music loops, five methods: dry one-file loop, end tail moved to the start, first-playthrough + infinite-loop files, short intro + loop, and post-exit overlapping restart
Source: [5 Ways to Make Perfect Loops for Video Game Music](https://www.youtube.com/watch?v=bIlkXq3r6_w) · was `seamless-music-loop-five-methods-tail-moved-to-start-intro-plus-loop-file-post-exit-tail-overlap`
- Render the track and listen across the loop point (duplicate the file back-to-back). If nothing carries past the end and there is no silence, use method 1.
- If a tail is cut off: cut the end tail and move it to the beginning of the file (method 2); audition the wrap.
- If the start must be clean: render a normal first playthrough file and a separate infinite-loop file with the tail at its start (method 3).
- To save space: make a short custom intro that ends the same way as the loop ends, then the looping file (method 4).
- If a game-audio engine is available: put the file in a music playlist/segment, set tempo and time signature to match, set the entry cue at the start and the exit cue where the loop should restart; the engine plays the tail while restarting the file (method 5).
- Audition the whole chain several times (start, first wrap, later wraps) and pick the method that gives a unique natural start and an inaudible wrap.

### Ambience loop from a longer recording: zero-crossing start on both channels, muted guide copy, reclaim the audio before the start, crossfade, trim at the guide, test the seam, export and test in the target engine
Source: [Pro Tools | Sound Design Tutorial: Creating Ambient Loops](https://www.youtube.com/watch?v=MImRVsZqRjk) · was `ambience-loop-zero-crossing-start-guide-copy-reclaim-preceding-audio-crossfade-seam-test-in-engine`
- Audition the loop boundary by duplicating the file and listening across the join; note any click and any shift in texture.
- Zoom in and move the start to a zero crossing close on both channels.
- Duplicate the file and put a copy on an adjacent track, muted: a guide marking the zero-crossing start.
- Place another copy of the file after the first; with the trim tool reclaim audio before its start (dragging its start earlier) so the later copy's earlier material flows into the first copy's beginning.
- Add a crossfade across the overlap; adjust its length by ear.
- Using the muted guide copy, find the original zero-crossing start position and trim the later copy there, so the loop end corresponds to the start.
- Test the seam: duplicate the result and listen across the boundary, or scrub around the crossfade and boundary.
- Consolidate and export the loop (WAV); load it in the target engine as a repeating loop and listen to several repeats.

### Self-running ambient set: one-shot one-minute project-level envelope (fired by a dummy note clip) that counter-moves bass vs brightness across tracks, audio-follower swaps (noisy layer arrives -> dry down, reverb up), and an always-on mono drone on an aux
Source: [Let's build an... Ambient Set](https://www.youtube.com/watch?v=32xOzCW3M78) · was `ambient-set-one-minute-project-macro-and-audio-follower-swaps`
- Build the bed: an arpeggiated FM/pad part with some velocity sensitivity and a less regular arp pattern, a reverb return, and a granular texture whose grain position, size and pan are randomised per voice (not pitch) so each voice moves on its own.
- On a track that should respond to the occasional noisy/plucky layer, add an audio sidechain envelope follower listening to that layer, set to slow RMS, and map it to lower the track's dry volume and raise its reverb (pre-fader send or convolution wet).
- Create an aux/FX track with a synth set to a single always-on mono voice (drone that ignores keys), light unison/stereo beating, a steep low-pass filter, and a slow one-bar-or-longer LFO on cutoff/pulse width at partial depth; optionally a little phase modulation from the sub.
- Optionally route the arp's audio into the drone aux via a fast (audio-rate, non-averaged) follower, boosted, so the arp's rhythm subtly shapes the drone; also let the noisy-layer follower push the drone level up a little.
- Add a macro on the drone that moves octave/bass controls and phase-mod amount with different depths so changes arrive at different times; test by setting the macro to an extreme.
- Add a project-level bipolar MSEG, set its time to about one minute, draw up-then-down-then-back, and map it: + to the drone's bass macro, + to a high-frequency/brightness parameter on the arp, a small detune on one oscillator, and an inverted amount on another oscillator so it swings the opposite way.
- Make a dummy track with one clip holding a single note, set to launch immediately at transport start; set it as the note source for the project-level modulators; set the envelope to one-shot, no loop.

### Three-layer 8-bar ambient loop: slow wavetable pad, octave-down saw drone, and random-gate 2-octave pluck arpeggiator
Source: [Make an Ambient Loop in Bitwig Studio Using Only Stock Devices](https://www.youtube.com/watch?v=sFckKx8rsCs) · was `three-layer-ambient-loop-pad-drone-and-random-gate-pluck`
- Set project tempo to 75 BPM and write or load an 8-bar held chord progression in A minor on Track 1 (Pad).
- Build Layer 1 (Pad): select a wavetable oscillator, route into a 4-pole low-pass filter (Sallen-Key style) with cutoff lowered slightly, set amplitude attack to ~3 s with a slowed fade-in curve (decay/sustain/release to taste), and slightly reduce sub-oscillator level.
- Add motion, width, and space to the pad: assign a 0.1 Hz classic LFO in unipolar mode to filter cutoff, set unison to 5 voices with slight detune, and chain chorus -> ping-pong delay -> reverb.
- Build Layer 2 (Drone Bass): copy the 8-bar pad MIDI clip to Track 2 (extracting/using bass notes), select a sawtooth oscillator with slight shape tweak pitched down 1 octave, increase filter-envelope (FEG) attack and lower filter cutoff for a soft bloom, and add an EQ boosting the low end.
- Build Layer 3 (Generative Pluck): copy the 8-bar pad MIDI clip to Track 3, select a sawtooth oscillator with slight shape tweak and pull sub-oscillator volume down, then insert an 8-step arpeggiator set to 2 octaves, quarter-note rate, randomized gate lengths, and random pattern mode.
- Shape and wash the pluck: set short amp attack and short sustain for punch, raise filter-envelope attack and adjust FEG amount for per-note movement, then chain ping-pong delay -> hall reverb with extended reverb time and elevated high-band reverb factor.

### Seamless ambience loop via post-render zero-crossing split, micro edge fades, half-swap, and equal-power crossfade
Source: [How To Make a Seamless Ambience Loop](https://www.youtube.com/watch?v=vvE2rZK130A) · was `post-render-zero-crossing-swap-and-equal-power-crossfade-ambient-loop`
- Export/render the ambience with all real-time plugins printed and re-import the dry audio file into the session so no real-time processors remain active during loop editing.
- Locate the quietest spot in the ambience without cutting any standout sound event in half, and split the region into two halves at a zero crossing.
- Apply the smallest possible micro fade-in and fade-out to the outer start and end edges of the two regions to prevent clicks or pops when exported audio is later compressed by a playback or game engine.
- Reverse the order of the two regions (place the second half first and the first half second) so the original start and end meet in the middle while the new loop boundaries are the original continuous split.
- Overlap the interior junction slightly and apply an equal-power crossfade to blend the original ending smoothly into the original beginning.
- Duplicate the edited loop back-to-back on the timeline and listen across the wrap-around boundary to confirm there are no clicks, pops, or rhythmic artifacts before final export.

### Cross-fed dual-delay ambient looper: pass a captured loop between two delays with complementary effects and crossfader-controlled feedback
Source: [Live Ambient Looping Ableton Live Tutorial](https://www.youtube.com/watch?v=9nIAWeC5oc4) · was `crossfed-dual-delay-ambient-looper-with-crossfader-feedback-and-complementary-fx`
- Create two delays (the 'loopers'), link their delay times and set them to the longest tempo-synced value; lower the tempo to lengthen the loop (about 2 s at the example tempo of 100 BPM). Set dry/wet to 100% on both.
- Route the delays into each other: delay 1 receives delay 2's output and delay 2 receives delay 1's output, so audio can pass back and forth.
- Put a crossfader (or MIDI slider/knob) on the outputs: fully to one side you hear delay 1, fully to the other you hear delay 2. Map feedback so the side being listened to has feedback all the way up (about 95%) and the other side drops, letting a loop be committed from one side to the other.
- Feed the live input into delay 1 through a gate/on-off control: turn it on to commit a performance into the delay, then turn it off to freeze the loop. With the input off, returning to side 1 blocks the signal coming back from delay 2, which clears the loop.
- Put different effects after each delay, ideally complementary ones such as an auto-filter (low-pass that removes highs) on one side and a treble-adding texture/erosion-style effect on the other; record on one side, then crossfade to the other to commit the loop into the other effect chain, and keep passing it back and forth.
- Optionally send both loopers and the live input to an independent reverb send for space. Try the crossfader in the middle for glassy, lo-fi blends; choose a dipped crossfader curve for a controlled slow fade, or constant power to recover level that effects have reduced.
- Record the output of one delay to a new audio track once an interesting loop, sweep or texture has developed, and save it for later production use.

### Make a pad/atmosphere loop on a musical bar length: pick a stable section, stretch to 2/4/8 bars, overlap the restored start over the end, consolidate to inspect the summed seam, then hide repetition with non-repeating modulation
Source: [Infinite Loop Atmospheres - Psytrance Tutorial Ableton](https://www.youtube.com/watch?v=UwkOSag2-z0) · was `pad-atmosphere-bar-length-loop-overlap-restored-start-consolidated-seam-check-and-non-repeating-modulation`
- Listen to the whole pad and find a stable section: skip the attack ramp at the start and the release at the end (keep them aside if you want the original beginning/ending), and avoid sections containing recognisable one-off sounds.
- Choose a region that makes musical sense as a phrase, and aim for a loop length of 2, 4 or 8 bars (a division of 16), not an odd length like 3.75 bars. Stretch the region to that bar length if needed; cut at zero crossings.
- Duplicate the region and check the plain join: look at waveform direction (if the start goes up, the end should go down), including the larger overall shape, not just one cycle; add fades if there is a small click.
- Make the overlap seam: trim the start of the loop region; the removed part is what you crossfade. Drag the clip start backwards to restore the removed beginning so it overlaps the end of the same loop (an 'infinity' overlap of start and end).
- Consolidate/bounce the overlap so you see the summed waveform, with warp off so nothing alters it; inspect the seam for small discontinuities. Keep everything on one track so the overlap actually sums.
- If the seam does not fit, nudge the restored beginning until it resolves nicely, then stretch again to the exact bar length and try a different warp mode if a tiny pop remains.
- Optional: put the original pad attack in front of the loop and fade it in fully (long fade) into the loop; then loop the body to the end.
- Hide the repetition: add modulation that does not repeat on the loop cycle, e.g. a chorus at an unsynced rate, or a noise texture whose frequency is moved by a slow LFO; layer another texture/noise if useful.
- Blend with a little delay and reverb to smear the loop, compress gently, and EQ down any recognisable artefact (source: an ugly sound around 200-300 Hz). Judge in context with the other track elements.
