# Stereo width: Haas, mid/side, detune, short-IR and mono-safe widening

Goal: Widen sounds without phase problems: asymmetric L/R processing, Haas delays with phase offsets, short-IR wideners, band-split widening (highs wide, lows mono), chord-split panning and stereo filter/ladder spread.

**Theory:** Width comes from L/R differences (time, pitch, filtering). Correlation near +1 = mono, 0 = wide, negative = cancellation risk. Haas delays (5-30 ms) widen but comb-filter in mono.

**Hear it:** `sample-lab/theory/stereo_width.py`

## Workflow
1. Keep below ~120-150 Hz mono.
2. Prefer decorrelation: slight detune, different LFO phases, different filter cutoffs or chord notes split L/R.
3. Haas: 5-20 ms on one side, automate amount; check mono sum.
4. Mid/side: widen only the high band; short-IR widener with width trim.
5. Measure correlation; back off if it goes negative.
6. Hear the theory: run `/home/box/audio-tools/bin/python sample-lab/theory/stereo_width.py` from the repo root and compare the sections; reuse its functions as a starting point for renders.

## Source techniques (merged, numbers kept)

### Width by processing left and right differently (L/R EQ, one-sided saturation, formant shift, slap times) with a mono-safe parallel blend
Source: [12 Ways To Widen Your Sounds Like A Pro](https://www.youtube.com/watch?v=Z2mgB3LYkgQ) · was `asymmetric-left-right-processing-width-mono-safe`
- Most organic: make L and R different sources - record an analog synth part twice, or use two different claps/variants - and hard-pan one left and one right.
- L/R EQ: EQ each side differently (e.g. brighter left; right with highs reduced and mids boosted).
- Mid/side EQ only helps if the sound already has side content (a single mono output has none): boost sides more than mid.
- Parallel width chain: keep a dry chain untouched and add a second chain with a Haas/width effect followed by distortion; mix the wet chain in slowly until width appears while mono compatibility stays good.
- Saturate only one side (pan the drive to the right, leaving the left clean).
- Chorus as the old-school widener for mono synths - note it can sterilise the tone.
- Haas via delay (widest but sacrifices phase integrity): one side ~1 ms, the other ~6-20 ms, low feedback, EQ the delay; reserve it for supplemental pads/layers and avoid stacking it on already-reverbed/delayed sounds.
- Formant-shift one duplicate and leave the other unshifted, panned apart.
- Slap delay return: about 50 ms on one side and 75 ms on the other (tape-style delay preferred), feedback to taste - cleaner and less unnatural than Haas.
- Synth-side: two otherwise identical saws with a different waveform variant on one, panned L/R with the random(-phase) control turned down; or unison with per-voice pan and fine detune; or pan different filters per side; reverb also adds width.
- Check the mono sum after each method and back off the risky ones first.

### Haas delay + per-channel phase offset width, automated, with mono check
Source: [Principles of Mixing 38 - Stereo Widening with Haas Effect and Phase](https://www.youtube.com/watch?v=msDDpbSvdPc) · was `haas-plus-phase-offset-width-automated`
- Start with the mono source through a stereo tool set to pass-through; confirm it is centered.
- Add a delay between left and right. Large offsets are heard as an echo; stay in Haas range (≤ ~20 ms, and for some sounds even 15 ms is noticeable) so it reads as width/position instead.
- Sum to mono: time offsets cause comb filtering (static phaser-like coloration). Reduce the delay or skip the effect if the mono sum sounds hollow or wrong.
- Add phase offset (filter-based phase shift) to one channel instead of, or with, the delay; it only moves some frequencies so it is more mono compatible.
- Combine a small phase shift with a small delay shift (try either direction) to place the sound wide and out of the way of centered kick/snare; as an alternative to panning it stays on both sides.
- Automate the widener: off for verses, on (or wider) when a drop hits, or sweep from wide to mono for contrast.
- Before rendering, do a final mono check of the full mix.

### Widen a pad without phase smear: high-band pan LFO or hard-panned chord split
Source: [Merged from 2 YouTube how-to transcripts](None) · was `pad-width-no-phase-smear-highband-pan-or-chord-split`
- Start from a good but narrow pad. Avoid broadband chorus/imager wideners (phasy/warbly, phase issues in lows/mids) and frequency stereo-spread (often not truly wide, can sound inside-out). Choose a method: A) high-band pan LFO on the same patch (steps 2–5), or B) interleaved chord split across two hard-panned layers (steps 6–9).
- Method A: Insert multiband pan / band-limited auto-pan. Solo or target the high band only so lows stay centered.
- Method A: Draw a sine (or subdued sine) pan path so highs slowly swirl L↔R. Try bar-length (4/4) for gentle immersion or 16th-note rate for more motion.
- Method A: If 16ths feel too pronounced: switch to a less extreme pan profile and/or lower overall mix/amount of the pan effect.
- Method A: A/B before/after in context: pad should envelop more without the washy phase of chorus/imager on full-band signal.
- Method B: Duplicate the synth instance with identical settings and copy the MIDI to both tracks.
- Method B: On track A piano roll, mute every other note top→bottom; on track B mute the complementary set bottom→top so together they reconstruct the full chords but separately play different notes.
- Method B: Hard-pan A fully left and B fully right; play together for maximum width.
- Method B: Check a correlation/phase meter: split technique should sit near ~0 (very wide) without deep negative swings; compare vs chorus (often flangy + negative correlation) and spreader (weaker width).

### Mono-safe width tricks: a 100%-wet short room IR as a stealth widener with width trim and gain make-up, a drawn and smoothed auto-pan rhythm, and Haas kept ≤15 ms split across bands tilted in opposite directions
Source: [3 Stereo Width Tricks (That Sound Great In Mono)](https://www.youtube.com/watch?v=Mm5eO24aAec) · was `short-ir-widener-width-trim-drawn-pan-multiband-opposite-haas`
- Insert convolution reverb on the chords at 100% wet with a short, thin room IR and decay reduced to ~20% so no tail is heard. Audition other short IRs for different timbres.
- Sum to mono: the widened chords drop in level. Instead of lowering the wet mix, follow with a width control at ~65% and raise gain ~6.5 dB to level-match.
- Rhythmic pan for arps/synths: auto-pan at ~50% amount, try LFO shapes, then draw a custom stepped pan curve and add smoothing to round its edges. Optionally switch rate to unsynced Hz and set by ear to fit the part.
- Add a touch of multiband treble-only reverb before the panner for air; adjust pan mix lower for just a flutter, or full for strong L/R jumps.
- Haas: duplicate L/R with a delay on one side. Keep it at ≤15 ms and tune it while listening in mono until acceptable.
- Fix the lopsided tilt: split into bands, tilt the mid band to the right and the treble band to the left, then reduce width and re-level.
- Apply these to one headline sound (incidental FX/ear candy for Haas) while keeping most of the mix centred.

### Perceived width from narrow↔wide juxtaposition, real double-tracked (not cloned) hard pans, and a mono-safe stereo bed: mid-side EQ that nearly kills the mids on a send, plus reverb that decorrelates only the sides while the dry center stays untouched
Source: [Get A Wide Mix Without Any Issues!](https://www.youtube.com/watch?v=zscsukQNOLU) · was `width-by-juxtaposition-ms-sides-reverb`
- Audit the arrangement: if everything is always wide, listeners adapt and nothing feels immersive. Plan narrower (near-mono) sections that precede the wide moments so the spread reads as a change.
- For L/R width on a featured layer (e.g. vocals, guitars): use two real performances or differently processed takes of the same line and pan them apart (source example ~30 either way). A/B against a hard-panned clone of one take — the clone will not create the same image.
- Build a mono-safe stereo bed for bass or a dense layer: send or parallel-process through a mid-side EQ and cut the mid channel hard (source: about −30 dB) so almost only sides remain on that path; optionally lift selected side bands. The dry center path keeps the mono power.
- Feed that sides-heavy path into a reverb so the sides gain space while the middle stays completely dry and raw — mono fold-down still has the dry center.
- Optional: light sidechain from drums into competing wide layers so mono-focused hits still punch. Check the whole mix in mono.

### Correlation-meter-guided widening: Haas fails mono (comb filter), stereo phaser + M/S side gain, linear vs detuning chorus, and a per-band width map (mono lows, moderate low-mids, widest upper mids, restrained highs)
Source: [Stereo Width Part 2 - Widening](https://www.youtube.com/watch?v=LcAcmBKryxE) · was `correlation-meter-widening-haas-comb-fail-stereo-phaser-ms-side-gain-linear-vs-detune-chorus-multiband-width-map`
- Put a correlation meter / vectorscope on the part. Read it: +1 = identical channels (mono), 0 = fully independent (maximum safe width), negative = opposite polarity that will cancel in mono. Mono-sum a very wide source to hear the change (a negative-correlation choir changed tone audibly; a moderately wide supersaw barely changed).
- Test pure Haas: delay one channel by a fixed few ms, then mono-sum. Hear the comb-filter colour (it behaves like a comb-filter device). Do not use this as the widening method.
- Create real stereo from mono with a stereo phaser (default settings are a fine start): each channel gets different delay/filtering, so the meter leaves +1 while keeping the phaser character modest.
- Scale the width with mid/side: split into mid (common to L and R) and side (difference), and raise or lower only the side gain. Compare wet/dry: the core tone should stay the same because only existing content is boosted or cut.
- Pick the chorus type: a linear (non-detuning) chorus for natural instruments or classic synth leads, which only gets a bit quieter in mono; a detuning/unison-style spread chorus for thin, harsh digital synths that need thickening (it changes a little in mono but does not collapse).
- Apply a multiband width map: split at ~100 Hz (try 100-300 Hz) and keep that band mono; low-mids up to ~1.6 kHz a little narrower but still solid; upper mids the widest, pushed until correlation touches 0 but does not cross it; highs (mostly transients) not too wide so they do not vanish in mono.
- Check in the full mix with bass and drums and in mono, then trim band widths.

### Background pad that sits behind the track: sine + saw (wavetable ~67%) through a 12 dB low-pass at ~460 Hz with no resonance, light 3-voice unison (~20%), EQ high-pass 65 Hz and 12 dB low-pass 4.33 kHz (Q 0.63), then mid/side EQ that high-passes the MID up to ~600 Hz while the SIDES keep lows down to ~110 Hz and get a high-shelf lift from ~1.35 kHz, so the pad lives in the stereo sides, plus a small bell cut
Source: [Pad Sound Design in Wavetable for Beginners | Ableton Live Tutorial](https://www.youtube.com/watch?v=YduLklXcofM) · was `background-pad-sine-plus-saw-lp-460hz-12db-3-voice-unison-20pct-eq-hp-65-lp-4k3-ms-eq-mid-hp-600hz-side-hp-110hz-high-shelf-1k35-pushes-pad-behind`
- Osc 1 = sine; enable osc 2 = saw (wavetable position ~67%); lower the track volume to compensate.
- Filter: 12 dB/oct low-pass at ~460 Hz, resonance 0.
- Unison (shimmer-style) with 3 voices, amount ~20%.
- EQ 1: high-pass ~65 Hz with a low Q; 12 dB/oct low-pass at ~4.33 kHz, Q 0.63.
- EQ 2 in mid/side mode. MID: high-pass around 600 Hz so the centre keeps only mids and highs.
- SIDES: high-pass less (~110 Hz) and add a high shelf boost from ~1.35 kHz; add a small bell cut where it builds up.
- Group the two EQs and A/B against the source pad; optionally add a kick-keyed sidechain compressor for a light pump.

### Mono-compatible wide mix: level-only panning, balance in mono first, side-boost only on textures, and panned/narrowed FX returns
Source: [How to Mix in Stereo... Without Sucking in Mono (part 1)](https://www.youtube.com/watch?v=spaqBr-cCFw) · was `mono-compatible-wide-mix-level-only-panning-mono-first-balance-side-boost-for-textures-and-panned-fx-returns`
- Check how the mono sum treats each part: centred parts unchanged, hard-panned parts ~6 dB lower electrically (~3 dB perceived); note which parts matter to the song.
- Balance in mono first: pan everything centre, make the main EQ decisions so each part has its own space without relying on panning.
- Pan: keep backbone parts (drums, bass, lead, key harmony) near the centre; pan textures (pads, rhythmic noise) as wide as you like.
- Optionally push textures beyond hard-pan: route them to a stereo group and raise side gain with mid/side processing (turn the mid down, make up gain), knowing this disappears in mono.
- Delay returns: feed a mono delay from the part and pan it hard opposite the dry signal (bouncing depth) or hard on the same side (part seems further out; mono version gets drier).
- Reverb returns: either widen the reverb past 100% (more space in stereo, quieter in mono) or narrow it to mono and pan it with or opposite the dry part so the dry/wet balance stays the same in mono for parts whose reverb matters.
- A/B stereo vs mono: the mono version should still make musical sense with the backbone intact.

### Widen a mono source with cascading parallel doublers: 40/80/120 ms copies at -2/-5/-10 dB, all 100% wet, plus an optional parallel chorus and slow modulation rate
Source: [The Phaser-Flanger Secret Professional Producers Use](https://www.youtube.com/watch?v=cVdEtw225rA) · was `cascading-parallel-doubler-width-40-80-120ms`
- Insert a doubler (short modulated stereo delay) on the source and set its delay time to ~40 ms (range ~20-40 ms); set amount to taste.
- Put the doubler in a parallel rack/bus and add an empty chain (or keep a dry send) so dry and doubled signals are mixed with chain volume faders; set the doubler 100% wet.
- Duplicate the doubler chain twice and set the copies to ~80 ms and ~120 ms delay.
- Taper the chain levels so the latest is quietest (about -2 dB for 40 ms, -5 dB for 80 ms, -10 dB for 120 ms) and add a utility/trim after the rack to pull overall gain back to the dry level.
- Optionally add a chorus as another 100%-wet parallel chain, turn its amount up and set its chain fader low for extra shine.
- Switch the doubler modulation rate from synced to Hz, set ~1-3 Hz with a lower amount, copy those settings to the other chains, and reduce amount further on the latest copies; A/B against dry.

### Haas widening with explicit L/R offsets: an unlinked time-mode delay delaying one side by ~1 ms (0% feedback, 100% wet, filter off, -1 ms track-delay compensation), or a two-chain rack with a hard-left delay chain at ~15 ms (under the ~40 ms fusion threshold) against a hard-right dry chain, each chain -3 dB, pans narrowed to taste; plus side-only mid/upper boost with low-cut sides
Source: [4 techniques to widen your sound - production tips for more stereo width](https://www.youtube.com/watch?v=gcIE-g8G-cU) · was `haas-split-delay-1ms-15ms-two-chain-setup`
- Method A: insert a delay on the track (before compressors/dynamics), switch from sync to time (ms) mode, feedback 0%, dry/wet 100%, filter off, unlink left/right.
- Set one channel to about 1 ms and leave the other at 0 ms; A/B with bypass; adjust the ms to taste but stay under about 40 ms.
- Set the track's delay compensation to -1 ms so the undelayed channel is truly on time with the rest of the mix.
- Method B: make a rack/bus with two parallel chains: 'delay' and 'dry'. On the delay chain put a delay in time mode, feedback 0%, 100% wet, about 15 ms. Pan the delay chain hard left and the dry chain hard right.
- Turn each chain down about 3 dB to compensate for the summed level, then pan both chains narrower than hard L/R and rebalance their levels to taste.
- Optional for true-stereo sources: mid/side EQ: cut low frequencies on the side channel, boost side mids/highs; solo bands to check.
- Sum to mono and check the part does not thin out or comb-filter; reduce the offset or narrow the pans if it does.

### Mono vs stereo audit with a vectorscope + correlation meter (panning a mono source does not make it stereo)
Source: [Mind-Blowing Mixing Tips - Be Advanced in Stereo Width, Stereo Field, Phase Correlation, Panorama](https://www.youtube.com/watch?v=E3HK05_GhLY) · was `mono-vs-stereo-correlation-meter-audit`
- Insert a vectorscope + correlation meter plug-in on the master bus (or on individual channels).
- Solo one source at a time and press play; watch the correlation dot and the vectorscope shape.
- Classify: narrow vertical line AND correlation dot stuck at +1 without shaking = mono; cloudy/wider shape with the dot moving between 0 and +1 = stereo (it can be very narrow and still stereo).
- Check channels that look stereo (two waveforms) the same way; if the line is vertical and the dot is pinned at +1, treat it as mono content.
- Pan a mono source partly or fully left and re-check: the scope line and the +1 dot stay the same, confirming panning only changes L/R loudness, not stereo-ness.
- Record the map (mono / stereo / panned-mono) and use it to decide which sources need real width treatment later (different phase or frequency content L vs R).

### Mid-side EQ to trim only the stereo (side) content: low-pass harsh side highs, remove side energy below ~150-500 Hz, keep side below mid level, then width ~50% if still wide
Source: [Art of the Mixdown - Part 007 - Mid-Side EQ](https://www.youtube.com/watch?v=2NESTvG0NQc) · was `midside-eq-stereo-content-trim`
- Keep any normal stereo low cut as is, leave the width control at 100%, and put an analyser that shows mid and side side by side after the source.
- Play and look for ranges where side content is excessive (e.g. very top end ~12-13 kHz+ on a drum loop, upper mids from hats).
- Switch the EQ to mid/side mode, select the side channel, and low-pass the harsh very top of the side only; optionally duck/high-pass side mid-range clutter while keeping some side content.
- If still too wide for the other drums in the bus, reduce overall width (about 50% on the drum example) so side content concentrates in a sweet spot (6-10 kHz in the example).
- On a warm mid-range pad: high-pass the mid channel to remove sub, apply a more radical low cut on the side channel, and a gentle side high roll-off to keep warmth; take a touch more width out.
- Add width back naturally with reverb at the processing stage if needed, then A/B by ear.

### Unmask dense ambient mixes with complementary Sum (Mid) EQ cuts that preserve lush stereo sides
Source: [A better way to EQ? Mid-side for mixing ambient music](https://www.youtube.com/watch?v=yd7_oy4vFXo) · was `ambient-mid-channel-complementary-eq-unmasking`
- Insert an M/S-capable EQ on the focal drone/pad track and switch its processing mode from Stereo to Sum (Mid) so edits target only the phantom center.
- Solo the focal track and sweep a bell band to locate its core body frequency (e.g. ~500 Hz) and upper presence/sizzle band (e.g. ~2 kHz), then apply gentle Sum boosts at those frequencies.
- Insert a second M/S EQ in Sum (Mid) mode on the competing wide ambient/reverb bed and apply a complementary cut at the focal track's core frequency (e.g. ~500 Hz) at a musical depth.
- A/B the full mix against both (a) no EQ and (b) the exact same EQ curves switched to Stereo mode, confirming that Sum-only cutting preserves lush stereo side fullness while removing center crowding.
- If adjusting the Side (Difference) channel as well, monitor a correlation meter and use targeted Side EQ cuts rather than broadband width reduction to tame out-of-phase bands without collapsing the whole stereo field.

### Split any stereo pad or bus into parallel Mid and Side FX rack chains for independent saturation, filtering, and complementary EQ
Source: [Ableton Live Utility Plugin Secret Trick to Increase Width](https://www.youtube.com/watch?v=lORu0zmSKzc) · was `parallel-mid-side-rack-split-independent-processing`
- Insert a stereo utility plugin on a stereo pad or bus, switch its width control to Mid/Side balance mode, group it into a parallel effect rack, and name the first chain 'Mid' with balance set to 100% Mid.
- Duplicate the chain, name it 'Side', and set its utility balance to 100% Side; bypass/enable the entire rack to verify both chains summed together sound identical to the dry stereo signal.
- On the Side chain, insert a standard stereo EQ to high-pass/filter unwanted low-end from the sides, and optionally raise the Side chain level slightly to widen the image.
- Insert a saturator on the Side chain (and/or independently on the Mid chain) and add moderate drive for harmonic stereo excitement, optionally placing an EQ after saturation to shape tone.
- Optionally apply complementary tonal shaping across chains—such as boosting ~1 kHz on the Side chain while cutting ~1 kHz on the Mid chain—to enhance perceived width through contrast.
- Collapse the track or mix briefly to mono after the rack to verify that core musical body remains intact when side information cancels out.
