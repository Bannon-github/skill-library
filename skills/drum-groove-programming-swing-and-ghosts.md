# Drum groove programming: genre patterns, swing, ghost notes and sparse ambient beats

Goal: Program grooves that feel right: four-on-floor, half-time future garage, sparse ambient kits with accent maps, ghost snares, swing amount, and phrase variation every 2/4/8 bars.

**Theory:** Groove = placement + velocity. Swing delays every second 16th (50% straight, ~58% subtle, 66% triplet). Ghost notes at 20-40% velocity fill gaps; backbeat on 2 and 4 anchors.

**Hear it:** `sample-lab/theory/rhythm_polyrhythm.py`

## Workflow
1. Pick tempo and feel: house 120-128 four-on-floor; garage/halftime 130-140 with snare on 3; ambient 70-100 sparse.
2. Place kick and backbeat first; bring drums in early (by bar 2-5, ~10-12 s) unless the arrangement calls otherwise.
3. Hats: 8ths/16ths with velocity accents; swing 54-62% for laid-back, keep kick/snare straight.
4. Ghost snares/rims at 20-40% velocity around the backbeat; reversed flairs before bar 4.
5. Vary: A-B-A-C over bars, fill or empty bar every 8; sparse ambient = kick on bar 1 of each phrase.
6. Process: LP kick in garage, band-limit rims, light sidechain of foley to kick, 12-bit grit optional.
7. Hear the theory: run `/home/box/audio-tools/bin/python sample-lab/theory/rhythm_polyrhythm.py` from the repo root and compare the sections; reuse its functions as a starting point for renders.

## Source techniques (merged, numbers kept)

### Build a loose future-garage/ambient drum groove in layers: halftime kick and rim, a guide 'base hat' on every 'and', accent hats and rims on hand-swung 16ths (some early, some late, some on the grid), flair hats from one sample with a reversed copy, then faded Foley chops for crunch. Process it with LP24 on the kick (about 1 kHz, 30% resonance) and a band-passed rim (about 1.5 kHz), a frequency shift on the hat group (example -898 Hz), the rims vocoding themselves with chorus, a fast unsynced auto-pan and phaser on Foley (about 6.1 Hz), a half-note volume duck on the hat group, and a 12-bit lo-fi sampler with gentle clip/saturation on the drum bus
Source: [Future garage / ambient drum patterns, layer by layer, plus post-processing](https://www.youtube.com/watch?v=e4zq3HQdcIY) · was `future-garage-ambient-drum-groove-halftime-kick-rim-base-hat-loose-swung-accent-hats-rims-reversed-flair-hat-faded-foley-chops-lp24-kick-1k-rim-1-5k-freq-shift-self-vocode-halfnote-duck-12bit`
- Core: kick plus main rim in a halftime two-step (one-drop/dub feel), or fulltime with the snare on 2 and near 4.
- Add a guide 'base hat' on the 'and' of every beat to feel out the spaces. It may be muted in the final mix.
- Add 2-3 accent-hat layers on other 16ths/8ths. Swing the 2nd and 4th 16ths by hand and not precisely: some hits on the grid, some a little late, some early, until it feels right. Do the same with accent rims for mid-range knock. Group and duplicate the loop, then vary it every 2-4 bars (move hits, swap a sound, stop a layer briefly, a small filter sweep).
- Make flair hats from one hat sample with velocity changes for bounce, plus a reversed copy placed every so often.
- Foley crunch: chop a recording (silverware, paper) into single clicks. Line the transients up roughly with a grid value just before the main rim, or on a swung 16th. Fade each chop in and out to soften the transients. Add a transient-heavy 'mid knock' layer (example: celery snaps).
- Filter the kick with LP24 at 30% resonance and the cutoff around 1 kHz (range 800 Hz-3 kHz depending on the kick). Put the rim through a band-pass/high-pass blend at about 1.5 kHz with a little resonance and filter saturation.
- Put a frequency shifter on the hat group (example: down 898 Hz), and on other groups as needed. Shifting up gives brighter chill percussion, shifting down gives darker lo-fi. EQ before and after, and re-tune individual elements if one goes weird.
- Vocoder on the mid-range rim group: use the self-carrier mode (left as carrier, right as modulator) and enable its chorus.
- Put an auto-pan and phaser at a fast unsynced rate (about 6.1 Hz) on the Foley layer, so each pass of the loop lands differently.
- Put a volume LFO ducking on half notes over the whole hat/Foley group.
- Lo-fi: put a 12-bit sampler at a 22.5 kHz sample rate on the hat group. On the drum bus, run a 12-bit/44.1 kHz stage into a hard clipper (about 2 dB drive) and a symmetric soft saturator (about 1.7 dB). Keep it subtle.

### Add drums to a gorgeous slow pad track without crushing it: map the track's accents first, put kicks only in bar 1 (plus one ghost note) of each 4-bar phrase, snares on bars 2 and 4 with a big reverb only on the second round and a reversed-reverb swell before bar 4's downbeat, view the grid at double tempo (67 to 134 BPM) to find off-kick hat spots, alternate two hats' brightness with a 2-bar LFO on an EQ, add a ride in only two places, and let a quiet high-passed noise bed seep into the gaps, ducked by the percussion with about a 3 s release
Source: [Spacious ambient / lo-fi drums that still have character](https://www.youtube.com/watch?v=BcbSwdsC7W8) · was `spacious-ambient-drums-accent-mapped-sparse-kick-bar-one-ghost-snares-bars-2-4-reverse-reverb-before-bar-4-only-double-tempo-grid-lfo-eq-hats-ducked-noise-bed-3s-release`
- Listen through the pad track and mark the accents (example: a big block chord at bars 9 and 13) and the space at the end of each 4-bar phrase. Decide per phrase whether that space stays empty for the listener or gets busier percussion.
- Kicks: put them in bar 1 of the 4-bar phrase only, plus one ghost note just before the repeat. Roll off the very low end. Put a compressor on the pad group, sidechained to the kick, so the pads gain a gentle bounce.
- Snares: put them on bars 2 and 4. On the second round only, send to a big lush reverb (EQ on the return). Print that reverb, reverse it and place the swell only before the downbeat of bar 4, not bar 1, so it doesn't get monotonous. Add a short widening delay to the swell.
- Shorten the snare and rim-shot tails: warp the snare in Beats mode, preserve transients, loop-forward, and set the envelope to 0 so it rings out less.
- Temporarily double the project tempo (example 67 to 134 BPM) so the click shows subdivisions. Place two hats outside the kick hits, slightly ahead of the bar line, then go back to the real tempo.
- Put an LFO on an EQ's frequency, alternating between about 80 and 100 (as spoken) at a 2-bar rate, so the second hat is always the darker one, like clockwork, without drawing automation.
- Make the main hat/percussion line soft and crackly. Apply a swing groove to the audio (a jazz 5/4 swing template), then pull the transient amount right down. Automate a stereo delay's width so the high notes are wide and the low ones go mono. Glue-compress the peaks and use gain automation to level the quiet hits.
- Add drummer character: a ride only at the end of bar 3 and straight on the downbeats of bars 7-8, a few panned glass Foley hits, and chopped toms. Saturate and low-cut the toms and lower their transients.
- Swap a stock cymbal for a cymbal/organic swirl through delay, large-hall reverb and a vocoder. Automate the vocoder, reverb and delay dry/wet and fade it in.
- Noise bed: run a noise generator through a ducking envelope (depth about x8, threshold low, release about 3 s), keyed by the percussion and high-passed. Set it very low, about -13 to -17 dB, so noise seeps into the gaps about 3 s after percussion stops.

### Human drums on any step sequencer: four-on-the-floor kick, eighth hats with the hats that land on the kick turned down, 56% swing, a 16th-hat layer only on the second bar with every other hit softer, open hat on the last step of bar 2, a loose clap built from 3-4 stacked clap tracks nudged early/late with varied velocity and pitch, a track with an odd 24-step second bar and an 8-bar reset, random sample-start drift on the closed hat, and a pumping bus compressor
Source: [Drum programming Tips for ANY machine](https://www.youtube.com/watch?v=Fj7E0DXML1o) · was `velocity-and-flam-groove-on-step-sequencer`
- Program a four-on-the-floor kick.
- Eighth hats: lower the velocity of the hats that coincide with the kick so the off-beat hats stand out; set swing to about 56%.
- On a second hat track, add 16th hats only in the second bar of a two-bar pattern, with every other hit lower in velocity.
- Put a softer, slightly pitched-down open hat on step 15 of bar 2 with a little reverb send.
- Loose clap: copy the clap to 3-4 tracks; leave one on the grid, push one a little early, one later and one even later; vary velocities and pitch one copy up (and one far down, quieter, high-passed); add a little reverb.
- Make one track 32 steps with the second bar shortened to 24 steps and a pattern reset every 8 bars (128 steps), so it cycles against the bar.
- On the closed hat, route a slow, free LFO (odd length) at low depth to sample start, with a soft attack.
- Balance the claps down, then add a pumping bus compressor; if the kick blooms too much, shorten it and tune it down slightly.

### Program drums for any electronic genre from one foundation (kick on 1, snare on 2 and 4): four-on-the-floor vs two-step (kick on 1 and the 'and' of 3) families, offbeat open hats and 16th closed hats, a tempo-to-genre map (house/techno 120-130, trance 138-150, garage 128-135, breaks 140-150, DnB 170-180, halftime dubstep/trap 140), set syncopation spots, uniform swing on every second 8th/16th, and 2/4-bar variations with a tom fill and crash
Source: [How To Write Drums for ANY Electronic Music Genre](https://www.youtube.com/watch?v=L0mST_BaaBA) · was `genre-drum-pattern-families-tempo-map`
- Foundation, 1 bar of 4/4 on a 16th grid: kick on the downbeat (beat 1), snare on the backbeats (beats 2 and 4).
- Four-on-the-floor family: kick on every beat, open hat on every offbeat (the third 16th of each beat), closed hats on every second 16th to fill gaps. Tempo map: 120-130 BPM house/techno (128 typical house), 130-140 techno to trance, 138 typical trance, 140-150 trance, 170-180 hardcore (mute the extra 16th hats at high tempo).
- Two-step family: foundation plus one kick on the 'and' (offbeat) of beat 3; closed hats on the remaining 8th notes (open hats can swap in on some). Tempo map: high 120s to mid 130s garage, 140-150 breaks, 170-180 drum & bass (174 typical).
- Halftime: at 140-150 BPM double every note length/position of the two-step (1 bar becomes 2) for dubstep; add 16th closed hats with varied velocity for trap.
- Syncopation for four-on-the-floor: claps on the last 16th of beat 1 and the offbeat of beat 2, repeated per beat pair, or moved to the second 16th of a beat; the same rhythm can go on a low tom. For two-step: rims on the last 16th of beat 2 and the second 16th of beat 3, and on 16ths leading into snares; extra kicks on offbeats or 16ths depending on tempo.
- Swing: delay every second 8th (8th swing) or every second 16th (16th swing) by the same amount. Every sound on a swung step (e.g. hat and clap together) must get the identical offset; or use the DAW's groove feature.
- Variation: duplicate to 2 bars and change the clap pattern in bar 2; duplicate to 4 bars and put a high-to-mid-to-low tom fill on syncopated 16ths in bar 4; crash on the downbeat of bar 1 and rides on every beat at low velocity.

### Organic downtempo/electronica groove at 115-120 BPM (Christian Löffler style): deep kick plus a tom made from the same kick (shorter, softer attack, band-passed), filtered rim with a small room, 3-4 layered hand claps with pre-claps placed slightly earlier and varied per hit, a shaker family cut from one sample at different transpositions, frequency-split hats, dark noise percussion and an ambient noise loop, all glued into small rooms; then a warm sidechained piano/pad bed
Source: [How to make ELECTRONICA and DOWNTEMPO like [Christian Löffler] [Cercle]](https://www.youtube.com/watch?v=3zIsQfKtUno) · was `organic-downtempo-groove-kick-tom-from-kick-layered-offset-claps-shaker-family-room-sends`
- Set the tempo to 115-120 BPM. Kick: a deep, thumping kick with an EQ low cut below its useful low end.
- Tom from the kick: duplicate the kick sample, shorten it, raise the attack so the initial thump/click disappears, and cut lows and super-highs (band-pass to the mids).
- Rim/snare: a rim sample with super-lows and super-highs cut, sent to a slightly longer, small room reverb with a little chorus.
- Clap crowd: a main organic clap on the backbeat plus 2-3 hand-clap layers placed slightly before it (one clearly earlier as a pre-clap, one in between). Vary each layer's placement a little per hit. Group, glue-compress with a fastish attack and send to a very small, narrow drum room (100% wet, short decay).
- Shaker family: copy one shaker sample three times, cut different pieces and transpose some (e.g. -6 and -2 semitones). The main piece plays at the start and half of each bar; the others fill the gaps; vary velocities. Darken one copy (e.g. a wet vocoder/filter) and pan it slightly behind.
- Hats: a bright transient hat with slight L/R panning, a lower shaker-like layer of the same sound, and a bright shaker loop on top, each in its own range.
- Percussion: a noise hit darkened and a second copy transposed down hard; a snare panned slightly left just before the end of the bar. Send to the room.
- Ambience: one or two noise/rain-like loops low under the groove.
- Warm bed: simple piano dyads at low velocity, smoothed attack, EQ out boom and super-highs, glue, sent to a long hall. Add a long reversed piano layer and a warm wavetable pad (closed filter, chord with an added octave). Sidechain both to the kick and keep them behind the drums.

### Filtered 'vibey' drum bus: low-pass the kit down to ~1 kHz with a 500 Hz-1 kHz boxy boost, add gentle tube saturation, send it to reverbs already in the mix (a pitched/chorused verb and a low-cut, EQ'd, chorused hall), then automate sends into an 8 s+ plate (low cut ~500-600 Hz) only at phrase ends, and ride the bus volume up into the end
Source: [How to Get a Vibey Filtered Drum Sound (ambient / indie mixes)](https://www.youtube.com/watch?v=_MgJJpqxcn8) · was `filtered-vibey-drum-bus-lowpass-1k-boxy-mid-tube-drive-borrowed-verb-sends-automated-long-plate-throws`
- Start from a plain, fairly thin drum sound (kit preset, loop or synthesized drums).
- Insert an EQ: low-pass the top end down to roughly 1 kHz and add a broad boost between ~500 Hz and 1 kHz for a meaty, boxy mid-range.
- Add a gentle tube-style saturation/distortion (tone controls minimal).
- Send the drums to reverb returns already set up for other parts (e.g. a vocal verb with pitch-shift/chorus/width into 100% wet reverb). Keep it low and try what's there before making new ones.
- Send to a hall return that has a chorus and heavy EQ on the wet signal itself (low and high cut), so the reverb is filtered too.
- Create an 'accent' return: a plate with 8 s+ decay and low cut ~500-600 Hz. Automate the drum send to it so it only opens at the ends of some bars/phrases, and leave it open longer near the end of a section.
- Automate the drum bus volume (gain/utility device) to rise gently towards the end of a section to build energy.
- A/B the bus with all plugins off and on, alone and in the full mix.

### Ambient dub-techno kit: a 909-style kick pitched to peak just below 50 Hz, heavily bit-crushed with the mids removed; a clap pitched down 2 semitones with low sustain and short decay (rim-shot feel) on the last beat of every second bar into a huge parallel reverb; ghost and shaker hits high-passed and run through phaser, delay and reverb, hard-panned left/right; a noisy hat as constant dust; a chopped break bit-crushed and high-passed to only above 2-3 kHz; drum bus saturated at 50% wet
Source: [How to make Ambient Dub Techno like Rhythm & Sound in Ableton with free plugins](https://www.youtube.com/watch?v=sNdpvcQqrP8) · was `ambient-dub-techno-kit-sub-50hz-crushed-kick-pitched-down-rim-clap-phaser-ghosts-hard-pan-dusty-hat-crushed-break-hp-2k`
- Kick: a 909-style kick pitched down until its peak sits just below 50 Hz; bit-crush it heavily and cut a lot of the mids.
- Clap: a 909-style clap on the last beat of every second bar, pitched down 2 semitones, sustain down and decay short so it sounds like a rim shot; bit-crush it and send to a huge reverb on a parallel chain.
- Ghost hits: a few percussion samples placed by hand; high-pass the rumble, add phaser, delay and huge reverb, and pan them hard left and hard right.
- Shaker: two hits from a shaker loop in a sampler, high-passed, phaser for constant movement, into the big reverb.
- Dust: an old drum-machine hat that sounds like enveloped white noise, played as a constant background.
- Break: chop a funk break into a sampler, rearrange slices into a fairly regular beat, bit-crush it, add phaser and reverb, and EQ out everything below ~2-3 kHz so it only fills the top.
- Drum bus: saturate heavily with dry/wet at 50%.
- Drone: an m9 chord (e.g. F#m9) on beat 1 of every second bar from a filtered saw + square, pushed back with chorus and reverb.
- Bass: a filtered square wave with notes between the kicks; add a kick-keyed compressor so they never overlap.
- Chords: saw + square an octave below, heavy low-pass with resonance, filter envelope with a little attack and decay under 1 s, velocity to filter (lower velocity = darker); bit-crush instead of distortion, cut lows and crusher highs, phaser, heavy compression so level stays even as the filter opens, then huge reverb; automate delay feedback across the track.
- Response melody: square + saw an octave higher with a slow LFO on the filter, answering the chords.

### Ambient breakbeat drum bed: simple kick/snare spine, a high-passed break as top loop, end-of-phrase break swaps, saturated drums that enter together with the bass
Source: [BETTER AMBIENT DNB IN 8 MINUTES | Ableton ambient drum and bass tutorial](https://www.youtube.com/watch?v=g11aNq3C7gg) · was `ambient-breakbeat-drum-bed-filtered-top-loop-end-of-phrase-break-swap-saturated-drums-enter-with-bass`
- Pad foundation: play the chords, move the middle notes up one octave, and add a long, deep reverb so the chords become a pad; optionally layer a contrasting second pad (one bright/shimmery from heavy unison, one clean and melancholic).
- Spine: program a basic DnB kick and snare structure; make every second snare hit a different sample.
- Top loop: take a break, cut all lows and mids with EQ so only the percussive top remains, and layer it over the spine.
- Phrase ends: cut the top loop at the end of each 4- or 8-bar phrase and drop in a completely different break bit; optionally layer a second classic break under the whole pattern.
- Saturate/distort the drum bus (a heavy crunchy saturation on the highs in the source) for fuller, punchier drums.
- Melody: a 4-bar call melody fading in and out with half-bar gaps, and a brighter response melody that fills those gaps.
- Arrange: intro (chords opened up with an LFO/filter or fade, top loop only) -> hook (bass and saturated drums enter together) -> bridge (one melodic instrument, e.g. reverb/delay piano in the same scale) -> second hook -> outro with everything muted except one instrument.

### Write epic cinematic percussion by register: sparse low accents, denser high rhythms that land on the same accents, each part programmed separately, wide velocity contrast, one focus instrument, and upbeats into the accents
Source: [How to Write EPIC Cinematic Percussion (like Hans Zimmer)](https://www.youtube.com/watch?v=N3L7UeMk4sk) · was `cinematic-percussion-register-density-independent-parts-velocity-contrast-focus-instrument-upbeats-slow-attack-track-delay`
- Split the percussion into low, mid and high registers and treat the pattern as an arrangement across those registers, not as one rhythm copied everywhere.
- Program or play each part on its own. Do not copy the bass-drum performance onto the toms and other parts, even when they play similar figures.
- If a part was entered on the grid, humanize timing only: apply a small relative position random (source: between -5 and +5) and apply it again if more deviation is needed. Do not randomize pitch.
- Write sparse accents in the low register, often on the first beat of each bar. Use a sub bass drum that is almost non-hearable just to anchor that first beat, and combine it with a more aggressive bass drum.
- Write denser rhythms and between-hits in the mid and high registers (rototoms, higher toms, sticks). Avoid putting those fast dense rhythms in the low register.
- Line up the denser high-register hits so their accents coincide with the sparse low accents, rather than playing against them.
- Increase velocity contrast: put accents at 127 and the softer notes around 56-68, instead of keeping velocities close together.
- Layer more percussion instruments than you think for an epic action pattern (source compares rototoms plus one tom with rototoms plus three toms).
- Choose one clear focus instrument for the pattern (source: sticks). Let the other parts support it.
- When the pattern needs high-frequency information, add a high-frequency instrument such as sticks or piccolo-snare brushes rather than boosting the low drums.
- On the second repetition of a repeating pattern, bring in something new that is rhythmically a little different (source: thunder toms, an additional bass drum, darbuka).
- Add upbeats that lead into the big accents to build energy and groove, including a full bar of upbeats and switching between eighth notes and triplet notes.
- If an instrument has a long attack, set a small track delay (source: 20 ms) so its hit point, the loudest point of the attack, lands on the beat. Confirm the sign by ear because the transcript does not say negative or positive.
- When a melody or picture moment needs space, leave out the in-between percussion and keep the main accents.
- Optional feel: use a triplet grid when the cue wants a floaty, bigger-than-life landscape feel; keep a binary grid for the straighter driving patterns.

### Early-but-subdued drums for atmospheric electronic/post-rock songs: one consistent drum pattern through verse and chorus with a drum-bus filter that removes the highs and some lows in the verse and opens for the chorus, a 100%-wet dark ~1.5 s bus reverb, a 1/16 delay plus short-decay chamber on the snare for a big whoosh that dies fast, and humanized hat velocities and panning
Source: [The Sound Of: Talos (Drums, Synths, Chords and Arrangement)](https://www.youtube.com/watch?v=rK-LuD36vJQ) · was `filtered-verse-drums-dark-wet-bus-reverb`
- Program one consistent kick/snare/hat pattern that runs through both the verse and the chorus.
- Route all drums to a drum bus and automate a filter (low-pass + high-pass or EQ) so in the verse it cuts out the highs and some of the lows, then opens fully in the chorus.
- Kick: filter it down slightly so it is not abrasive. Hats: clean up slightly.
- Snare: EQ, then a delay set to 1/16 note (turned up just enough that it sounds like a loose, multi-hit snare), then a chamber reverb with its decay shortened so it behaves like a gated reverb: a big whoosh that dies away quickly. Tweak in context.
- Send the drum bus to a reverb at 100% wet (no dry), decay about 1.5 s, and EQ off a little of the reverb's high end to keep it dark; enable it in the chorus.
- Humanize the hats: an occasional roll, varied velocities, and per-hit panning changes; compare against flat velocities/no panning to confirm.
