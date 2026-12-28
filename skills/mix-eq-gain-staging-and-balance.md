# Mixdown workflow: gain staging, subtractive EQ, dynamic EQ, multiband and saturation

Goal: Mix a track to a reference: gain stage to sensible levels, balance with faders first, subtractive EQ (high-pass non-bass, cut mud 200-400 Hz), the three-questions dynamic EQ approach, mid/side EQ, gentle multiband low control, selective saturation and parallel processing.

**Theory:** Masking happens when parts share frequency and time; cut before boost. Static clashes -> static EQ; dynamic clashes -> dynamic EQ keyed to the focus element; mono clashes -> mid-only cuts.

**Hear it:** `sample-lab/theory/eq_mix_balance.py`

## Workflow
1. Gain stage: each track peaks ~-12 to -6 dBFS, bus headroom ~-6 dB; import a reference track at matched loudness.
2. Balance with faders and pan before any EQ; kick and bass first, then lead/vocal, then the rest.
3. Subtractive EQ: HP everything that isn't bass/kick (100-250 Hz for pads), cut mud 200-400 Hz, harshness 2-5 kHz with narrow Q.
4. Three questions: what is the focus? is the clash static or dynamic (dynamic -> dynamic EQ keyed to the focus)? where in stereo (centre focus -> mid-only cut)? EQ last.
5. Mid/side: keep lows mono (side HP ~120 Hz), boost air on sides lightly; multiband: gently compress/expand the low band only.
6. Saturation: tape/tube on pads before space, selective lo-fi grit on one element, parallel blends level-matched.
7. Check mono, small speakers, and A/B against the reference; leave ~-6 dB for mastering or target loudness (e.g. -14 LUFS stream).
8. Hear the theory: run `/home/box/audio-tools/bin/python sample-lab/theory/eq_mix_balance.py` from the repo root and compare the sections; reuse its functions as a starting point for renders.

## Source techniques (merged, numbers kept)

### EQ for balance in three questions: what is the focus, is the clash static or dynamic (sidechained dynamic EQ), and where in the stereo field (mid-only)
Source: [I HATED Mixing Until I Learned This Hack](https://www.youtube.com/watch?v=2cR4omOL6p4) · was `eq-balance-three-questions-focus-static-vs-dynamic-sidechained-dynamic-eq-mid-only-when-competitor-is-mono`
- Set general volume, stereo placement and compression first; EQ for balance comes after those.
- Ask what the focus of this section is and which other sounds still compete with it (often the parts you chose to mix louder).
- For each pair, ask whether the overlap is static or dynamic: does it change when the focus pauses, gets louder or quieter, or moves to different notes?
- For a dynamic clash, insert a dynamic EQ on the competitor and set its sidechain input to the focus track. Adjust the depth (how drastic), resolution (detailed vs broad) and any frequency ranges to ignore.
- Ask where in the stereo field the clash happens. If the focus is mono (centre) and the competitor is stereo, switch the dynamic EQ to mid-only (or wrap it in M/S encode/decode) so only the centre is ducked.
- A/B against a static scoop: compare the competitor's level and life in the focus's pauses and in its side channel.

### Mid-side EQ: center the bass, tame mid problems, widen with side mids/highs
Source: [Mid Side EQ Simplified - A Powerful Tool for Stereo Mixing](https://www.youtube.com/watch?v=kEiILPm1VSc) · was `midside-eq-bass-focus-width-depth`
- Enable mid/side on the EQ. Confirm mid ≈ mono sum of L+R and side ≈ L minus R (spatial difference, not merely hard-panned parts).
- If a synth/sample has overly wide bass: solo sides, high-pass the side channel to remove bass so sides keep ambience/air while lows become narrower and centered; A/B with full stereo.
- If a lead/pad resonance is mostly mid-localized: solo mid vs side to locate it, then cut the problem band on the mid channel only.
- Optionally boost a little top end on the sides after mid cuts so width/air remains; for mix problems where stereo EQ mushifies everything, cut only the mid band that holds the squeaky/scratchy energy (example: guitars in mid) and leave lush side reverb/ambience alone — even boost that same band on sides if you want air back.
- For width/depth: try a subtle boost in the upper midrange on the sides (not only extreme high shelves) — transcript finds upper-mid side boosts create more depth/aliveness than highs-alone width tricks. Keep mastering-style moves modest.

### Mix pads for role, EQ clarity, energy, and width control
Source: [5 Tips for Mixing Pads and Synths for a Full, Clear Sound](https://www.youtube.com/watch?v=6NXqV9jWJ1s) · was `mix-pads-role-eq-width-clarity`
- Decide pad role (lead evolving bed vs background atmosphere) — mix moves follow the role.
- View long-average spectrum to see which bands the pad occupies vs vocals/keys.
- High-pass the pad to leave room for kick/bass; stop before the pad thins excessively; likewise HP reverb/delay returns (~100 Hz) to prevent buildup.
- In busy mids/highs, use gentle tonal EQ or dynamic EQ sidechained to conflicting elements (e.g. snare/vocal) only as needed.
- Automate mute/filter/FX across intro/verse/chorus so pads shape energy while staying supportive.
- If pads steal stereo space: collapse toward mono and pan, or multiband-narrow only conflicting bands while keeping air wide.

### Multiband dynamics on a synth/pad bus: gentle low-band control, upward expand for weak lows, slow-attack top band
Source: [Ultimate Compression Tutorial Pt.5 - Multiband Compression quick settings for Drums and 2bus](https://www.youtube.com/watch?v=T2poUGh6qPg) · was `multiband-low-band-gentle-control-and-expand`
- Bypass all bands except the one covering the problem range; solo that band to hear exactly what it acts on.
- Boomy lows: on the low band start aggressive to find it (e.g. -24 dB range, very fast attack), then ease off; a slower attack lets the initial transient/punch through and reduces the range after it, while a very fast attack chokes it.
- Real-world gentle setting: low band only, crossover ~92 Hz (acts like a dynamic low shelf), range ~1.5 dB, opto mode, fairly fast attack—'a couple of dB' makes a big difference.
- Weak lows: raise that band's gain (example +6 dB) and switch to expansion with lower threshold so the band stays down until a hit arrives, then returns to its boosted gain—cleaner low end between hits, bigger on hits.
- Harsh highs: on a top band use a slow attack so fast bright transients pass while sustained splashy energy is reduced; if it gets dark, add band gain to restore controlled brightness.
- Set attack/release as with a wideband compressor: release roughly in time with the music and listen to the breathing. Use a band only for range problems that come and go (a static EQ handles constant ones).
- A/B with the whole unit bypassed: splitting into bands with crossover filters shifts phase and tone even at zero gain reduction, so confirm the change is worth it.

### Frequency- and level-selective saturation, exciter, bit/noise grit and small-speaker transition
Source: [How to use DISTORTION properly in Ableton Live: Tips & tricks for Saturator, Redux, Erosion & more](https://www.youtube.com/watch?v=MWzBoFOOzco) · was `selective-saturation-and-lofi-grit-toolkit`
- Add saturation drive gradually and turn output down by the same amount to compare at matched loudness; decide whether the post-saturation clipper stage is wanted (adds more distortion) or off.
- Weight saturation by band: reduce drive on the low band so subs stay clean while upper harmonics remain (helps 808/sub cut through small speakers); push the high band and width for brighter grit. Avoid cranking the low band—sub content collapses.
- Level-selective: use a threshold/waveshaper mode where only signal above the threshold saturates, or an envelope-follow control that adds more bias/drive on louder parts (tube-style).
- Clipper use: set saturation so peaks are shaved (e.g. peak meter drops ~6 dB with little audible change), then raise the track level by the recovered headroom.
- Exciter: overdrive with its pre-distortion band filter aimed at the highs, low drive, low dry/wet, a touch of tone—adds new harmonics instead of EQ boost to dull or lossy material.
- Vintage grit: subtle bit-depth/sample-rate reduction (old samplers ran ~12-bit at roughly 20-something kHz), small jitter; lower bits = noisier, lower rate = crunchy ringing. Or noise-modulation (erosion-like: sine, noise, wide-noise modes; width sets the noise band) at very low amounts; wide-noise adds stereo width.
- After heavy distortion on bass, re-add/restore sub (sub switch or low shelf) because distortion thins lows.
- Transition trick: cabinet/small-speaker sim on the master (small speaker, far/dynamic mic, mono) during an intro or bridge, then bypass when the full track drops.

### Soft tape/analog saturation on pads before space FX
Source: [How to mix Pads & Strings - The complete process - Part 1 - Saturation - Mini Series](https://www.youtube.com/watch?v=o71KYxEqPdU) · was `soft-tape-saturation-pads-before-space`
- Identify sterile/digital pad or synth-string sustains that need density. Goal is subtle analog juice, not crunch.
- Option A — low-CPU tape: insert a tape-delay emulator, set delay time to zero so only tape saturation remains (no echoes).
- Option B — gentle console/tape emulation: raise input until meters approach ~0 (not deep into red) for natural saturation; back off if obvious distortion appears.
- A/B dry vs sat: expect slightly fuller low-mid presence and mild soft compression—rewind/listen carefully; changes are subtle by design.
- Then continue the pad chain (EQ/chorus/delay/reverb). Keep this sat stage before big space so reverb blooms on the denser tone.

### Saturate drums without losing punch: an envelope follower reads the clean signal on a muted parallel chain, and its output drives a gain stage placed after the saturator so the saturated signal's peaks are pushed back up and its dynamic range is restored
Source: [Saturation Is Killing Your Mix](https://www.youtube.com/watch?v=GomiGC__HC0) · was `dynamics-restoring-saturation`
- Saturate the drums and watch the waveform: peaks get shaved and the drums stop hitting in the mix.
- Build two parallel chains: chain A holds only an envelope follower/peak controller and is muted (it just measures); chain B holds the saturator followed by a gain/utility device.
- Map the follower's output to the gain device in chain B.
- Set the follower base around 30-40% and the amount around 60-70%, then adjust until saturated hits match the original punch.
- Compare in the mix; for melodic loops combine with sidechain ducking to the drum loop for pump.

### Cloak-room check: put a steep low-pass last on the master to audition only the club-wall low end, diagnose kick-only vs masking mush vs clear priorities, then balance kick (reference) and bass with simple low and mid shelves while the check stays on
Source: [Why your low end sounds amateur (maybe)](https://www.youtube.com/watch?v=MsT_yjp5kpI) · was `cloakroom-check-lpf-shelf-low-end-balance`
- Insert a low-pass filter as the last thing on the master (or an audition bus). Sweep it so you mainly hear the sub/low body — the 'cloak-room check' (what you hear queuing outside the club).
- With the check on, A/B your low end against three failure modes: (A) kick-only / overly separated (amateur 'just kicks'), (B) everything masking everything (bass buries the kick; no danceable story), (C) clear priorities that still blend and groove as one part. Aim for C.
- Treat bass as having both a low band and a mid band (and sometimes highs). You will balance those bands separately with shelves, not as one fader.
- Solo or focus the kick under the cloak-room check; leave its level as the reference. Bring the bass in and use a low shelf to set its sub/low body against the kick until the kick stays readable but the bass has weight.
- Still under the check (or briefly off for mids): use a mid/upper shelf on the bass to sit its harmonic body against other mid elements without needing multiband or parallel tricks. Prefer the simplest shelf moves that get priorities clear.
- Remove or bypass the cloak-room filter and confirm the full mix still grooves; accept a little masking if the story is clear.

### Pad and drone layering from synth to mix: decide the role (pad follows chords, drone holds one note as a bed); a slow-attack/release poly saw pad with a subtle slow cutoff LFO, octave-down sub, unison and a different second wavetable; reverb on an aux treated as its own layer (low-cut, optional octave-up crystallizing effect and a slow LFO on overdrive mix) for timbral cohesion; a ping-pong looped sampler pad layered by splitting each chord (bottom two notes to one layer, top two to the other) and displacing octaves (+2 / -1); a drone from a tonal slice of a field recording, warped, looped, tuned to key, low-cut and reverbed, doubled two octaves down; then a top-down mix where the pad is EQ'd around bass and vocal with light sidechain and the drone goes in last at barely audible level
Source: [How to create AMAZING Pads & Drones (for any genre) - Sound Design Tutorial](https://www.youtube.com/watch?v=X2xijc3S8cc) · was `pad-vs-drone-roles-aux-verb-as-cohesion-layer-ensemble-split-octave-displace-tuned-field-drone-octave-copy-top-down-mix-drone-last`
- Decide the role: pad (follows the chord progression) or drone (one held note as an emotional bed).
- Pad: poly saw, add attack and release so chords blend in and out; low-pass with a small, slow LFO on cutoff; add an octave-down sub and unison for thickness.
- Add a second oscillator with a different waveform, a little unison, a slow pan LFO and an optional slow wavetable-position LFO at low depth; add chorus/dimension and an optional flanger-type filter with slow LFO on cutoff and mix.
- Create an aux return with a 100% wet reverb, low-cut its EQ, optionally add an octave-up crystallizing pitch effect and an overdrive whose mix is moved by a slow, shallow LFO; send the pad to it. Treat this return as a layer.
- Sampler pad layer: a one-note sample (pitched on C) in ping-pong loop mode with crossfade, attack and release added, enough voices; copy the chords to it.
- Split each chord: synth layer keeps the bottom two notes, sampler layer the top two; move the top pair up two octaves and the bottom pair down one; send the sampler layer to the same aux.
- Group the pad layers; apply shared EQ, light compression and a slowly opening filter automation.
- Drone: find a section of a field recording with a single pitch, loop and warp it, transpose to the track key, low-cut, add reverb on the channel; duplicate and drop two octaves.
- Top-down mix: with the main elements balanced, bring the pad in loud to hear clashes, cut its low end where the bass lives and its top where the vocal lives, add light kick sidechain; bring the drone in last until just audible, with less sidechain than the pad.

### Mix pads/strings per section: a breakdown EQ that keeps the low body (full sound) and a cloned drop EQ that rolls off more lows, switched by automation; pad submix with gentle glue compression (slow attack, long release); reverb placed after the compressor; in the drop sidechain only the reverb (or only the pad's low band) instead of pumping the whole pad; pan pads/strings like orchestra seating with similar parts opposite
Source: [How to Mix & Process Pads, Strings, and Similar Sounds](https://www.youtube.com/watch?v=pYHFKgJSkeQ) · was `section-switched-pad-mix-breakdown-eq-keeps-body-drop-eq-clone-cuts-lows-automated-swap-submix-glue-slow-attack-long-release-reverb-after-comp-sidechain-reverb-only-low-band-duck-orchestral-seating-pan`
- Route all pads/strings to a submix; keep individual EQs on each.
- EQ A (breakdown): leave some low end in so the pad keeps body; a gentle high lift if wanted. A/B against a full low cut to hear it go thin and harsh.
- EQ B (drop): clone EQ A so the tone stays close, then roll off more lows (ours: HP ~150-250 Hz) and slightly lower the pad relative to leads.
- Automate EQ A on / EQ B off in the breakdown and the opposite in the drop (stepped at section starts).
- Submix glue compression, gentle; for single pads use slow attack and fairly long release.
- Reverb after the compressor, a modest amount (too much pushes the pad back and fills the mix).
- Reverb swap: a plain reverb for the breakdown and a kick-sidechained copy for the drop, switched by automation; the dry pad is not ducked.
- Alternatively duck only the pad's lows on each kick (band-limited sidechain / dynamic EQ on the low band).
- Stereo: widen pads/strings moderately (wider = more forward, keep clear of leads); place similar-range layers on opposite sides like orchestral seating (e.g. violins L / brass R, horns L / cellos R); keep orchestral layouts authentic.
- Optional: light saturation to brighten pads/strings; A/B in the mix.

### Huge but tight bass: a maximum low boost near the 40 Hz fundamental first, then a high-pass near 40 Hz, a small 240 Hz cut and 4:1 compression
Source: [Andy Wallace Bass EQ Trick | Get Huge, Tight Bass In Your Mix](https://www.youtube.com/watch?v=zrWA9rglG24) · was `huge-tight-bass-max-boost-at-fundamental-then-high-pass-low-mid-cut-4to1-compression`
- Route the bass sources (e.g. DI and amp, or sub and mid layers) to one bus.
- First EQ on the bus: lowest band as close to the bass fundamental as it allows (~40 Hz; 35 Hz on that EQ); boost it all the way.
- Second EQ after it: high-pass filter up to around 40 Hz and low-pass some of the top end.
- Low-mid work: cut a little around 240 Hz (source: -1.6 dB), sweeping 200-300 Hz for the best spot; optional small upper-mid lift for amp/harmonic character.
- Compress the bus at 4:1 (threshold so it acts on the boosted lows; release to taste).
- A/B against the unprocessed bass at matched loudness.

### Three-mode master meter calibration for kick, snare, and bass starting balance (Peak, EBU R128 ML, VU)
Source: [How to Balance Kick, Snare, and Bass Like a PRO](https://www.youtube.com/watch?v=CrYj3TMIj3Q) · was `three-mode-meter-calibration-for-kick-snare-and-bass-balance`
- Insert a multi-mode meter (supporting Peak Standard, EBU R128 Momentary Loudness, and VU Standard) on the master/main bus and select Peak Standard mode.
- Solo the kick and set the kick channel fader until the peak meter hits -6 dBFS (occasional slight overs are acceptable); leave the kick fader fixed as your reference anchor.
- Switch the master meter to EBU R128 Momentary Loudness (ML): solo the kick and adjust the meter's pre-gain knob until the kick reads 0; mute the kick, solo the snare, and adjust the snare channel fader until the snare also reads 0.
- Solo kick and snare together, fine-tune the snare fader by ear if needed without touching the kick fader, and reset the meter plugin to default.
- Switch the master meter to VU Standard (optionally using a temporary 4-on-the-floor kick and 8th/16th bass pattern for steady readings): solo the kick and adjust the meter's pre-gain knob until the kick reads -3 VU, then play kick and bass together and adjust the bass channel fader until simultaneous kick+bass hits read 0 VU.
- Fine-tune the bass fader by ear without touching the kick fader, reset the meter to default, restore your song's actual kick/bass patterns, and do small recalibrations as you add EQ and compression.

### Kick and bass separation: FET compression with slow attack, transient-shaper gating of the kick tail, opto compression on bass, Pultec-style cut-and-boost at 60 Hz, 20 Hz low cut on kick
Source: [Still Layering Kick and Bass Without This? No Wonder It Sounds Muddy](https://www.youtube.com/watch?v=F8Kin7YtZXA) · was `kick-bass-separation-fet-slow-attack-transient-gate-tail-opto-bass-pultec-cut-and-boost-60hz-kick-lowcut-20hz`
- Decide which of kick or bass leads; usually the kick drives the track.
- Kick: FET compressor, 4:1, ~3 dB gain reduction, slow attack, quick release so the transient passes.
- Shorten the kick's decay tail with a transient shaper sustain control (gate-like), e.g. down toward 20.
- Bass: opto compressor, a fast model, to bring out harmonics.
- Bass EQ: Pultec-style boost around 60 Hz (source ~5 dB) and use attenuation to round it by trimming neighbouring frequencies.
- Kick: low cut at 20 Hz.
