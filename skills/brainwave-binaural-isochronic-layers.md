# Binaural and isochronic tone layers under music (audio construction only)

Goal: Build binaural (L/R frequency difference) and isochronic (gated carrier) layers under music: carrier pitch in key, beat/pulse rate, raised-cosine gating, pad foundation, notching the bed at the carrier, fades. No health claims.

**Theory:** Binaural beat = |fL - fR| perceived on headphones only; isochronic = amplitude gating at the target rate audible on speakers. Raised-cosine edges (~3.75 ms) avoid clicks.

**Hear it:** `sample-lab/theory/entrainment_tones.py`

## Workflow
1. Choose carrier in the song key (e.g. C5 523.25 Hz) and rate (e.g. 10 Hz, 14-18 Hz beta, 40 Hz).
2. Binaural: left = carrier, right = carrier + rate; layer octaves if desired.
3. Isochronic: gate a sine carrier at the rate with raised-cosine edges; verify rate in 20 s windows.
4. Music bed: slow pad, long reverb, ping-pong echo; notch the bed at the carrier pitch so the pulse stays clear.
5. Fade the layer in/out over 10-30 s; keep it 10-20 dB below the music.
6. Do not make health or cognitive claims in titles or text.
7. Hear the theory: run `/home/box/audio-tools/bin/python sample-lab/theory/entrainment_tones.py` from the repo root and compare the sections; reuse its functions as a starting point for renders.

## Source techniques (merged, numbers kept)

### Produce a binaural-beat meditation track: a two-chord pad foundation with long reverb and overlapping glided notes, a sparse echoing piano and subtle bass, volume-automated arrangement, then a binaural layer of two pure sines (440 Hz and 432 Hz for an 8 Hz difference) panned hard left/right, a narrow high-Q EQ cut at the carrier frequency on the music bus so nothing masks it, fades, a gentle limiter (~3 dB input, no audible gain reduction) and WAV/MP3 export at 44.1 kHz
Source: [Producing a Binaural Beats Meditation Track in Ableton Live (Step-By-Step)](https://www.youtube.com/watch?v=GndBM5EifHA) · was `binaural-beat-meditation-track-pad-foundation-long-reverb-glide-overlap-pingpong-echo-two-sines-440-432-panned-lr-8hz-narrow-notch-carrier-in-music-bus-fades-gentle-limiter-export`
- Pick a soft pad, play a simple two-chord loop (e.g. A then D), add reverb with high decay and wet mix, capture the MIDI and align chord changes to the grid; loop it.
- Layer a second pad for texture and a sparse piano phrase; add an echo with more feedback and ping-pong, plus a reverb with moderated wet mix.
- Lengthen notes so they overlap at chord changes and enable glide so pitch slides between them.
- Add a subtle low bass on the roots; lower all instrument levels to avoid clipping.
- Arrange with volume automation: bring elements in and out gradually; high-shelf boost and mid cut on bright parts; put delay before reverb.
- Binaural layer: a sine instrument at 440 Hz and a duplicate at 432 Hz; listen unpanned (wobble), then pan one hard left and one hard right; program one note across the whole track.
- Group the music tracks and add a narrow, high-Q EQ cut at 440 Hz on the group.
- Fade the beat in and out; set its level so it is quiet but noticeably different when muted.
- On the master, loop the loudest section and add a limiter with about 3 dB input and no audible gain reduction; export WAV 44.1 kHz and an MP3; test-listen later in a calm setting and adjust.

### Add an isochronic pulse layer under an existing track: a sine (or noise) carrier played by one long MIDI note, amplitude-pulsed at a chosen rate (e.g. 4 Hz) with a smooth-step pulse shape and a 0–100% isochronic blend, faded in and out by gain automation, with the pulse rate automated (e.g. 15 Hz → 4 Hz → 15 Hz) using ~10 ms parameter smoothing, carrier tuned by reference (440/432) or a custom note-to-frequency map and verified with a tuner, then mixed barely audible
Source: [How to Create Isochronic Tones in Ableton Live with Huon Studio](https://www.youtube.com/watch?v=WNewLv-kI2I) · was `isochronic-tone-layer-under-music-sine-carrier-midi-note-amp-pulse-blend-smooth-step-shape-fade-in-out-automate-pulse-rate-15-to-4-hz-and-back-10ms-smoothing-carrier-tuning-432-or-custom-map`
- Create a MIDI track with the tone generator; set the device output low (about -20 dB) so the layer starts quiet.
- Program one long MIDI note (or loop a short note while designing; chords also work).
- Set the pulse rate (e.g. 4 Hz) and raise isochronic blend from 0% to 100%; choose a smooth-step pulse shape.
- Add a gain utility and automate a ~30 s fade-in at the start and a 30–60 s fade-out at the end.
- Expose the pulse-rate parameter for automation, set parameter smoothing to 0.01 (10 ms), and draw breakpoints with typed values: 15 Hz at the start, 4 Hz in the middle section, back to 15 Hz at the end.
- Optional carrier tuning: switch the tuning reference (440 → 432 Hz) or load a custom note-to-frequency map and find the note that gives the target frequency (e.g. 528 Hz); confirm with a tuner set to the same reference.
- Set the track fader so the layer is barely audible under the music.

### Layered binaural + isochronic track architecture: carrier in the left ear and carrier+beat in the right (e.g. 100/104 or 100/110 Hz), octave-up/down copies for depth, an isochronic pulse ratio-locked to the beat rate (1:1, 1:2, 2:1) with sine pulse shape, optional left-right ping-pong pulsing, extra harmonic/anchor tone layers pulsed at the same rate, a slow lowpass sweep that fades harmonic layers in and out, panned drifting pink/white/brown noise atmosphere, a drone a fifth below, and a 'journey' of timed beat-rate segments with smooth ramps (e.g. 10 → 1.5 Hz descent)
Source: [Binaural Beats Are Boring… So I Built Something Else | Bisochronic® Studio](https://www.youtube.com/watch?v=bFaYEPLlIxQ) · was `layered-binaural-plus-isochronic-architecture-carrier-left-carrier-plus-beat-right-octave-layers-pulse-ratio-locked-to-beat-sine-pulse-pingpong-pulse-harmonic-layers-lowpass-sweep-noise-drift-drone-fifth-journey-ramps`
- Set the carrier (e.g. 100 Hz pure sine) in the left ear and carrier + beat in the right (e.g. 104 Hz for 4 Hz). Check with headphones: removing one side leaves a steady tone.
- Add octave copies at half and double the carrier at lower level.
- Add an isochronic pulse with sine shape on a layer at ratio 1:1 to the beat; try half and double. Change the beat and confirm the pulse follows.
- Optional ping-pong: pulse the layer left/right instead of on/off and raise depth.
- Add harmonic/anchor tones (e.g. a fifth or 12th above, or chosen fixed tones) pulsed at the same rate or left steady.
- Put a slow lowpass sweep on the harmonic layers (start ~6 s period, then longer) with adjustable intensity.
- Add a low pink/white/brown noise layer with slow auto-pan, and a low drone a fifth below.
- Build a journey: hold each beat rate for set minutes and glide to the next (e.g. 5 Hz 5 min → 2 Hz 5 min → 1 Hz; or a 10 → 1.5 Hz descent); export and keep a card listing every frequency and ratio.

### Speaker-safe brainwave layer in a DAW: either two fixed-frequency sines a few Hz apart summed in mono (e.g. carrier + 8 Hz for alpha), or a tremolo (auto-pan set to tremolo, high amount, ~40% shape) at the entrainment rate on a playable pad so chords themselves pulse, optionally with the sine pair underneath
Source: [How to Create Monaural Beats in Ableton Live (Step-By-Step Tutorial)](https://www.youtube.com/watch?v=aBiz2axINMA) · was `monaural-beat-two-fixed-sines-or-tremolo-at-entrainment-rate-on-playable-pad-speaker-safe`
- Option A: load a sine synth, set the oscillator to fixed frequency at the carrier (a key note).
- Put it in a rack/group, duplicate the chain, and set the second sine to carrier + target rate (e.g. +8 Hz). Keep both centred (mono).
- Check: mute one chain and the wobble disappears; both together give the monaural beat.
- Option B: on a pad or chord track, add a tremolo (auto-pan in tremolo mode), raise the amount high, set shape ~40%, and set the rate to the target Hz (e.g. 8 Hz).
- Turn off fixed pitch so the instrument plays normally; play chords and melodies so the whole harmony pulses.
- Add reverb after the tremolo and, if wanted, keep the Option A sine pair quietly underneath.
- Optionally copy the same tremolo onto other tracks of a meditation piece, then test-listen at length before sharing.

### Rate-ramp brainwave layer: a binaural pair centred on a fixed carrier (e.g. 200 Hz) with the beat split symmetrically (carrier minus beat/2 left, plus beat/2 right) and the beat rate moved over time, either as one eased (slow-fast-slow) ramp from a start to a target rate (e.g. 6 -> 1.5 Hz over minutes) or as a 'gearbox' of band steps (16 -> 10 -> 6 -> 2 Hz) that dwell for minutes and shift over ~1-1.5 min, with an optional return trip; a harmonic second pair (fifth/octave/12th) keeping the same gap, an isochronic amplitude pulse at the same rate blended in for speakers, and a brown-noise bed
Source: [Binaural Beats Explained: Build One in Your DAW with Binaura](https://www.youtube.com/watch?v=00oV6DJkK3E) · was `binaural-rate-ramp-eased-symmetric-offset-gearbox-dwell-shift-band-steps-harmonic-same-gap-isochronic-blend`
- Pick the carrier: e.g. 200 Hz, or an octave above the bed's drone root (A2 drone -> 220 Hz carrier) so it stays above the bass.
- Set the start beat: left sine = carrier - beat/2, right sine = carrier + beat/2 (6 Hz at 200 -> 197 L / 203 R); hard-pan each.
- Classic ramp: draw automation on both oscillators so the gap moves from the start to the target rate (e.g. 6 -> 1.5 Hz) over the ramp time, with an S-shaped (eased) curve; both frequencies move symmetrically.
- Gearbox alternative: write a schedule of band steps without skipping a band (e.g. 16 beta -> 10 alpha -> 6 theta -> 2 delta Hz), hold each for a dwell (default ~4 min; 30 s for previews) and shift between them over a gear-shift time (~1.5 min; 15 s for previews).
- Decide the ending: return trip (back up 2 -> 6 -> 10 -> 16), hold the last band and fade out after one dwell, or hold the final rate to the end.
- Optional harmonic: add a second pair at octave (397/403 for 200 Hz + 6), fifth (1.5x) or 12th (3x) of the carrier with the same gap, both pairs following the same rate automation.
- Optional isochronic blend: tremolo/VCA on the tones at the current beat rate (follows the same automation), depth ~0.6 for a partial dip or 1.0 to silence.
- Add a brown-noise bed (~-26 dB) and fade the whole layer in over ~10 s; set tone peak ~-14 dBFS; place under the pad/drone.

### Binaural 'meet them where they are' staged rate ramp: two fixed-frequency sine voices hard-panned L/R, right voice automated by clip envelope from beta to alpha (and on to theta and back), fast early drop then slow glide, one long note per layer so there is no loop-restart click, sat at about -24 dB under a 60 BPM drone bed
Source: [BINAURAL BEATS IN ABLETON - How to create and how to use them for healing and meditation music](https://www.youtube.com/watch?v=k40nANMRnG4) · was `binaural-staged-rate-ramp-meet-listener-in-beta-clip-envelope-presets-long-note-no-loop-click-minus-24db-bed`
- Create a MIDI track with a fixed-frequency synth (Operator: disable oscillators B-D, set A to Fixed, 200 Hz). Group it into an instrument rack and duplicate the chain; name the chains Left and Right and pan them hard left and hard right.
- Draw one note in a long clip (e.g. 144 bars, grid set to 8 bars, note stretched across the whole clip). The pitch of the MIDI note does not matter because the frequency is fixed.
- Make static preset clips: in each clip's envelope set the Right chain's frequency to carrier + beat (204 Hz = 4 Hz theta, 210 Hz = 10 Hz alpha) and name the clip after the state.
- Make a ramp clip: put a breakpoint at the start at the listener's likely state (e.g. 215 Hz = 15 Hz low beta) and one at about 4-5 minutes at alpha (207-208 Hz). Name it '15 Hz beta to 8 Hz alpha'.
- Longer journey (optional): start at 240 Hz (40 Hz) and drop most of the way within the first minute (e.g. to ~225 Hz by bar 17 at 60 BPM), then continue slowly to 214 Hz (14 Hz). Chain further stages into alpha, theta, then back to alpha. Copy the clips to the arrangement timeline for a fixed release, or launch them live from clip view for sessions.
- Set the project to 60 BPM, add a drone or pad bed (plus optional nature/water ambience and a soft lead), and pull the binaural layer down to about -24 dB. Check on headphones.

### Tempo-synced amplitude gate on a long ambient texture made from an auto-pan: beats mode at 1/16, stereo phase raised to 360 deg so left/right move together (on/off volume instead of panning), edge softness set with the shape and waveform controls, then a reverb after the gate to smooth it; amount knob brings the gate in and out
Source: [Ableton Live Tutorial - Gated Textures using Autopan](https://www.youtube.com/watch?v=RDubhupxDsw) · was `tempo-synced-autopan-phase-360-amplitude-gate-on-long-ambient-texture-shape-softened-edges-reverb-after-gate-amount-as-on-off`
- Drop the long texture on an audio track (an intro or breakdown element) and add an auto-pan; turn its amount up to hear it move left and right.
- Switch the auto-pan to beats (tempo-sync) mode and set the rate to 1/16.
- Raise the phase offset to 360 degrees.
- Fine-tune the gate edges with the shape control and the waveform selector (rounded/sine-like for soft pulses).
- Add a reverb after the auto-pan and raise its decay for a large room/hall, to soften the gating.
- Play it with the beat and automate the auto-pan amount down/up to take the gate off and bring it back between sections.

### Isochronic staged gate-rate ramp: hold -> linear glide -> hold, phase-integrated so pulses never jump, raised-cosine edges, fixed carrier
Source: [In-house: iso_ramp() in sample-lab/theory/entrainment_tones.py (render: out/entrainment_gate_rate_ramp.wav)](sample-lab/theory/entrainment_tones.py) · was `isochronic-staged-gate-rate-ramp-phase-integrated-raised-cosine-edges-fixed-carrier`
- Pick a fixed carrier (a pad chord tone works; 400 Hz in the reference) and write the stage list: hold at the start rate, one linear glide, hold at the end rate. Keep glides >= 8 s for a smooth feel.
- Build the per-sample rate curve by concatenating linear segments per stage.
- Integrate the rate into the gate phase: ph = cumsum(r)/SR mod 1 (in a DAW: automate the LFO rate on a free-running, non-retriggering LFO so its phase carries across rate changes).
- Gate shape: on for ph < duty; edges are raised-cosine ramps of ~4 ms, converted to cycles as edge*r and capped at duty/2 so fast rates still get a full on-plateau or a smooth bump.
- Multiply the fixed-pitch carrier by the gate; render, then mix it under the pad.
- Verify: count pulse onsets per 2 s window from a 60 Hz low-passed envelope; the counts should follow the stage plan (e.g. 12, 12, 11.5 ... 6.5, 6, 6).

### Binaural harmony from a whole chord instrument: duplicate the synth, detune one copy by a fixed number of cents (source ~16 cents), pan the copies hard left and right, and play a bright major-7 progression so every note and harmonic carries its own beat rate (beat Hz = f x (2^(cents/1200) - 1), e.g. F3 174.6 Hz -> ~1.6 Hz delta); choose cents from the target rate at the root, and use a fixed-Hz offset instead when the target is alpha or faster
Source: [FM7 Binaural Composing Brainwave Entrainment Harmony](https://www.youtube.com/watch?v=XiuEzb7ze4E) · was `binaural-chord-instrument-cents-detune-hard-pan-pitch-scaled-beat-rate-major7-progression-fmaj7-cmaj7-ebmaj7-g7-csus2-home`
- Pick the target beat rate and the progression's lowest root; compute cents = 1200 x log2(1 + target_Hz / root_Hz) (ours). Source check: 16 cents at F3 (174.6 Hz) gives ~1.6 Hz (delta).
- If the needed offset is more than ~30 cents (ours; e.g. alpha 10 Hz at low roots), switch to a fixed-Hz offset per voice (carrier method already in this skill) because a big cents detune sounds out of tune.
- Duplicate the chord instrument. Set copy A fine tune 0 and pan 100% L; copy B fine tune +cents and pan 100% R. Alternatively detune the entire second synth and pan the two synths L/R in the mixer.
- Write the progression: Fmaj7 <-> Cmaj7 twice, then Csus2, Ebmaj7 (borrowed major 7 for colour), Cmaj7, G7 (dominant pull), Dm7, back to Csus2. Use sustained whole-bar chords with soft attack.
- Build a beat-rate table: for each chord tone and its octave, beat Hz = f x (2^(cents/1200) - 1). Note how the chord yields a family of related rates (root, fifth, octaves).
- Check on a spectrum analyser (per channel) that L and R partials differ by the computed Hz; listen on headphones.
- Layer under a pad or drone and mix the binaural pair modestly (ours: -6 to -12 dB under the lead pad); keep reverb on a separate, centred send fed by both copies at low level.

### Isochronic tones via fixed-frequency sine, 360-degree auto-pan or square LFO pulsing, and timed rate automation
Source: [ISOCHRONIC TONES IN ABLETON - HOW TO CREATE & APPLY THEM PROPERLY](https://www.youtube.com/watch?v=Pd28UMiGoBI) · was `isochronic-tone-autopan-360-phase-and-timed-rate-ramp`
- Instantiate a single sine oscillator set to fixed-frequency mode and dial in the carrier frequency (demo: 100 Hz for testing, or 396 Hz for the session example).
- Create the isochronic pulse using Method A (softer): insert a stereo auto-pan effect, set amount to 100%, set phase to 360 degrees to convert stereo panning into mono amplitude pulsing, set rate in Hz to the target brainwave frequency (e.g. 4.5 Hz, 8 Hz, or 12 Hz), and choose sine for smooth pulsing or adjust shape/waveform for sharper attack (avoid random).
- Alternatively, use Method B (hard gating): insert a square-wave LFO set to the target Hz (e.g. 4.5 Hz) and map it directly to the carrier oscillator's on/off switch.
- Create a single continuous MIDI note spanning the full session length (demo: 15 minutes) on the carrier track, then automate the pulser's rate parameter across the desired arc (demo: start at 12 Hz low alpha, ramp down to 8.5 Hz, hold, then ramp back up to 12 Hz).
- Loop supporting ambient beds across the session (nature ambience, low drone, soft pad, sparse melodic motifs), and bring in an octave-higher copy of the drone on a separate track during the return-to-alpha ramp while keeping the low drone underneath for continuity.
- Set the isochronic tone level so it stays audibly distinct above the bed (demo: around -15 dB), then insert a gain utility on the master bus and draw curved fade-in and fade-out automation without touching the master fader.

### Key-matched isochronic carrier chord: detect the music track's key, tune a root drone, then stack the minor triad at ~50% modulation
Source: [Matching Pitch of Entrainment to a Music Track](https://www.youtube.com/watch?v=gG0aQHNCu1E) · was `key-matched-isochronic-triad-carrier-under-ambient-track`
- Prepare the music track: set the session length to the track length (the example track is 1 min 25.2 s) and, if needed, convert it to WAV for analysis.
- Detect the key of the music track with a key finder (example result: F minor).
- Add a tone track with a single sustained tone and tune it to the key's root in a useful octave that mixes with the music (example: F at about 174.6 Hz, looked up in a note-frequency table). Lower the music volume to check the drone is in key.
- Add amplitude (isochronic) entrainment to the tone track so the in-key tone pulses.
- Extend the single tone to the diatonic triad of the key: for a minor key add the minor third and fifth (F minor = F, A-flat, C), using a chord reference if unsure of the notes.
- Set the entrainment intensity (modulation depth) to about 50%, then balance: if the music dominates, keep the in-key tone layer prominent and let the music sit as background colour; the two reinforce rather than clash.

### Tempo-independent isochronic tone layer using a key-matched fixed-frequency sine carrier and millisecond-mode MIDI arpeggiator (1000 / Hz)
Source: [How to Create Isochronic Tones in Ableton Live (Arpeggiator Method)](https://www.youtube.com/watch?v=69LMnU3GwLo) · was `tempo-independent-isochronic-tone-arpeggiator-ms-mode-fixed-sine-carrier`
- Load a clean sine-wave synthesizer on a dedicated MIDI track and switch the oscillator to fixed-frequency mode, setting the carrier pitch precisely to a frequency that fits the track's musical key (e.g. 432 Hz or the tonic frequency).
- Insert a MIDI arpeggiator before the synthesizer so a single sustained MIDI note continuously retriggers the carrier without manual note-by-note programming.
- Convert the desired pulse rate from Hz to milliseconds using period_ms = 1000 / target_hz (for example, 8 Hz -> 125 ms; 4 Hz -> 250 ms) and set the arpeggiator rate to Free/milliseconds mode at that exact value. (Only use BPM-synced divisions—such as 1/8 = 4 Hz or 1/16 = 8 Hz at 120 BPM—if project tempo is strictly fixed.)
- Shape the synthesizer's amplitude envelope with a fast attack (just enough milliseconds to prevent clicks) and a short release so each pulse starts and ends cleanly as a rhythmic impulse rather than a continuous sine-wave wobble.
- Draw a single continuous MIDI note spanning the target section and lower the track fader so the isochronic layer sits gently underneath the ambient bed, working identically on both headphones and speakers.
