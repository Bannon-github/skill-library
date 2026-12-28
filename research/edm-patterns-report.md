# EDM Patterns & Recreation Techniques Report

Foundational research for the daily trending-EDM pipeline. Researched and written Monday, December 28, 2026 (America/Edmonton).

**Scope.** Three research questions: (1) how modern EDM is generated and produced, (2) what is trending in 2025–2026, and (3) what the all-time benchmark tracks share. The findings are turned into composition, arrangement and sound-profile patterns, then into concrete steps for our Python DSP + FluidSynth sample-lab pipeline, and finally into the skill pillars the library overhaul must cover.

**How to read the claims.** Every number carries its source (listed at the end). Anything marked **[synthesis]** is our own production reasoning built on those sources, not a sourced measurement. Anything marked **[house rule]** is one of Matt's standing preferences and overrides general EDM practice.

---

## 1. Executive summary

- **Great EDM is built on phrases, contrast and one memorable hook.** Sections are 8, 16 or 32 bars long and change on 8-bar boundaries. Energy rises and falls in a tension–release curve (groove → build → drop → breakdown → build → bigger second drop → outro). The hook is short, repeated and steady, often answered by a second phrase (call and response). The second drop changes something (a new layer, harmony voice or rhythm) instead of repeating the first.
- **The low end is an arrangement problem first.** Kick and bass share the 20–120 Hz zone, so they are separated by timing (bass plays between kicks or is ducked), by tuning, and by keeping everything under ~120 Hz mono and centred. Saturation on a mid layer lets the bass read on small speakers while the deepest layer stays clean.
- **Brightness, not bass, separates EDM from other genres.** In a 319,496-track measurement, the 60–250 Hz band holds 13–16% of spectral energy in almost every genre, while energy above 4 kHz runs from 11% (ambient) to 37% (dance/EDM and house). A bright, open top end is part of the EDM sound profile, which matches Matt's preference for bright mixes.
- **2025–2026 trends are revivals of groove-driven, melodic styles.** UK garage, speed garage and bassline, UK house, melodic house, French house, trance, progressive house and drum & bass (jungle, liquid, jump-up) are rising. The 2010s festival sounds (tropical house, future house, future bass, big room, trap) keep losing search share, though their production ideas remain in use. Nostalgic, familiar hooks and vocals sell (2026 Beatport top sellers include new takes on Sybil's 1993 "Free Your Mind" and "Groovejet").
- **All-time classics endure through a simple, singable motif, a strong groove, and disciplined repetition with small changes.** Examples: Daft Punk "One More Time", Stardust "Music Sounds Better With You", Avicii "Levels", Robert Miles "Children", Darude "Sandstorm".
- **For our pipeline**, the recipe is: pad-only intro with drums in by ~10–12 s, a steady mid-register hook on sampled piano, Rhodes, strings, nylon guitar or flute, warm chord beds, a mono sub, softened drums without clicking hats, phrase-end turnarounds, a contrasted breakdown, a lifted second drop, and a master at about −17 LUFS with true peak ≤ −1 dBTP.

---

## 2. Research findings

### 2.1 Modern EDM song-generation and production techniques

| Area | What the sources and practice describe | Why it matters |
|---|---|---|
| Procedural / rule-based generation | Rule-based algorithmic composition generates material from explicit musical rules (scales, phrase lengths, repetition rules) rather than by chance; procedural audio synthesizes sound from DSP models instead of recordings. | Fits our deterministic Python pipeline: rules give steady, repeatable melodies, which suits the "no random variation" house rule. |
| Hybrid sampled + synth | Sampled instruments (piano, strings, Rhodes, guitar) carry melody and harmony; synthesized layers (supersaw, sub, pads, FX) carry width, weight and movement. | Natural sampled leads avoid the shrill synth-lead sound Matt dislikes. |
| Arrangement engineering | Sections of 8/16/32 bars; intro, build, drop, breakdown, second build, second drop, outro; changes on 8-bar boundaries; the drop lands kick, sub, bass and hook on the same downbeat. | Gives a predictable energy map that can be planned bar by bar. |
| Groove and micro-timing | Swing on the off-beat subdivisions (UK garage commonly 25–40% on sixteenths, with kick and snare kept on the grid); ghost notes and percussion in the gaps. | Groove comes from timing and velocity, not from pitch movement. |
| Sidechain / ducking | Kick-triggered ducking of bass, chords and pads creates the pumping movement of house and EDM; volume shaping gives a repeatable curve. | Clears space for the kick and adds rhythmic motion. |
| Kick–bass / low-end architecture | Tune kick and bass, adjust note lengths and envelopes before sidechain, check polarity and timing in mono, add harmonics on a mid layer for small speakers, keep the deepest layer clean and centred. | Prevents mud and phase cancellation. |
| Stereo imaging | Supersaws and pads spread wide; sub and kick centred; lows kept mono. | Width without losing low-end power or mono compatibility. |
| Tension / release transitions | Turnarounds at phrase ends: silence, drum fill, FX build, filter sweep, reversal, overlapping delay, clap build; pre-drop thinning; one silent beat or bar before the drop. | Makes sections feel connected and makes the drop hit harder. |
| Loudness and spectral balance | Commercial dance/EDM masters have a median of −8.7 LUFS integrated and house −9.1 LUFS (314,876-track study); streaming platforms turn loud masters down. True peak ≤ −1 dBTP is treated as the floor. | Our delivery target (−16 to −18 LUFS) is quieter than commercial club masters by design; contrast inside the track matters more than absolute loudness. |

### 2.2 Currently trending EDM (2025–2026)

**Beatport, 2025 (year-end chart toppers).** UK garage, bassline and speed garage had "real momentum"; Afro house and Brazilian funk pushed further into the mainstream; progressive house "came back swinging with big, emotional moments"; drum & bass locked in new audiences; trance "resurfaced with classic melodies reworked for a new generation."

**SoundCloud, early 2025.** UK garage and bassline plays up 31%; minimal/tech house up 40% in the US; trance uploads up 29%, read as a shift toward "euphoric, emotionally charged" dance music as an alternative to darker industrial sounds.

**Splice producer-demand data.**
- Heading into 2026 (Splice/MIDiA "Sounds of 2026"): afro house search volume up 96% in 2025 with downloads up 778%.
- Reported mid-2026: speed garage downloads up 625%, second only to afro house; melodic techno up 140%. Speed garage runs roughly 130–135 BPM with a four-to-the-floor kick and a rolling, organ-like sub bass.
- Heading into 2027 (Sep 2025–Aug 2026 behaviour): speed garage searches up more than 160%; melodic house search share up 63%; French house search share up 38% with downloaders up more than 80% ("real revival"); afro house searches up over 50% but downloads flattening; hard techno up 27%; the drum & bass umbrella down about 6% while jungle rose 16% and jump-up and liquid each grew download share by more than 50%; hyperpop up 38%. Tropical house fell about 35%, and future house, future bass, big room and trap lost ground. Searches for plucks, pads, arps and leads grew 14% to become the largest sound category, while vocal searches fell about 24%.

**Beatport best-sellers, 2026 (Nov 16, 2025 – Nov 16, 2026).** Top artist HUGEL; top track ANOTR & 54 Ultra "Talk To You"; then Cloonee, Prospa & Sybil "Free Your Mind"; HUGEL tracks; Jamback "Positive"; Franky Rizardo "Shinjuku". Top label Defected. The summary: "House is still king on Beatport," and nostalgia was "one of the big threads of the year," with familiar vocals from older records.

**Deezer / Spotify year review, 2026 (France-focused).** Biggest 2026 genre growth on Deezer France: UK house; afro house stays top 3; UK garage rising; trance playlist stable with more psytrance; hard techno strong among 18–25s. Deezer's summary words for the year: "House, éclectique et David Guetta." Daft Punk remains No. 1 in Deezer's electro ranking.

**Tempo of trending tracks.** Beatportal's "50 Best Tracks" lists for 2025 and 2026 (as mirrored by DJ Pool Records) include a BPM per track. Of the 95 tracks with a readable BPM, the median is **132 BPM**; 63 of 95 (66%) sit between 126 and 139 BPM. Distribution:

| BPM band | 2025 list | 2026 list | Combined | Share |
|---|---|---|---|---|
| Under 120 | 4 | 5 | 9 | 9% |
| 120–125 | 6 | 4 | 10 | 11% |
| 126–129 | 11 | 8 | 19 | 20% |
| 130–134 | 9 | 13 | 22 | 23% |
| 135–139 | 11 | 11 | 22 | 23% |
| 140–149 | 3 | 7 | 10 | 11% |
| 150 and up | 2 | 1 | 3 | 3% |

(46 tracks parsed from the 2025 list, 49 from the 2026 list. These are editorial picks, not sales rankings.)

**Genre tempo centres (Mixgraph catalog medians, 343,499 matches):** deep house 124, melodic house 124, afro house 122, house 125, melodic techno 125, progressive house 123, tech house 126, UK garage 133, trance 138, progressive trance 128, future bass 140, dubstep 145, drum & bass 174, liquid DnB 174.

**Trending hallmarks [synthesis from the sources above]:**
- Groove first: swung or syncopated drums (2-step, speed garage), rolling basslines, bass as the hook in garage styles.
- Melodic and euphoric rather than dark: trance, melodic house and progressive house revivals are described in emotional terms.
- Familiarity: reworked classics, sampled or replayed older vocals, disco/French-house filtering.
- Instrument-led writing: rising demand for plucks, pads, arps and leads.
- Faster club tempos around 128–136 BPM dominate editorial lists, with drum & bass at ~174.

### 2.3 Top EDM songs of all time and why they endure

Billboard's "Best Dance Songs of All Time: 100 Classics" (staff picks) top 15:

| Rank | Track | Year |
|---|---|---|
| 1 | Donna Summer, "I Feel Love" | 1977 |
| 2 | Deee-Lite, "Groove Is in the Heart" | 1990 |
| 3 | Daft Punk, "One More Time" | 2000 |
| 4 | The Chemical Brothers, "Block Rockin' Beats" | 1997 |
| 5 | Frankie Knuckles feat. Jamie Principle, "Your Love" | 1986 |
| 6 | Stardust, "Music Sounds Better With You" | 1998 |
| 7 | Cerrone, "Supernature" | 1977 |
| 8 | Underworld, "Born Slippy (Nuxx)" | 1996 |
| 9 | Robin S, "Show Me Love" | 1993 |
| 10 | Chic, "Good Times" | 1979 |
| 11 | Skrillex, "Scary Monsters & Nice Sprites" | 2010 |
| 12 | Goldie, "Inner City Life" | 1994 |
| 13 | Afrika Bambaataa & Soulsonic Force, "Planet Rock" | 1982 |
| 14 | Avicii, "Levels" | 2011 |
| 15 | New Order, "Blue Monday" | 1983 |

Other benchmarks on the same list: Robert Miles "Children" (1995), Darude "Sandstorm" (1999), Daft Punk "Around the World" (1997), Modjo "Lady (Hear Me Tonight)" (2001), Eric Prydz "Call On Me" (2004), Swedish House Mafia "Don't You Worry Child" (2012), Zedd & Foxes "Clarity" (2012), Disclosure "Latch" (2012), deadmau5 & Kaskade "I Remember" (2008), Bicep "Glue" (2017), Above & Beyond "Sun & Moon" (2011).

**What makes them endure, by benchmark:**

| Benchmark | Style | Enduring trait (source or analysis) |
|---|---|---|
| Daft Punk, "One More Time" (No. 3) | French house | A chopped and re-pitched disco sample turned into a looping, filtered hook; heavy compression pump. |
| Stardust, "Music Sounds Better With You" (No. 6) | French house | One filtered disco/guitar loop and a short repeated vocal phrase carry the whole track. |
| Avicii, "Levels" (No. 14) | Progressive house | Chords i–III–VII–VI (minor lifting toward relative major) as wide, sidechained supersaw stabs at 126 BPM; the lead motif starts on beat 3 of bar 2 while bass and vocal start at bar 1, a two-beat stagger that keeps forward momentum; the vocal sits in the breakdown; the second pass adds a rising line. |
| Robert Miles, "Children" | Dream/piano trance | A sweeping piano melody over a steady trance groove; the piano version is the one that broke through. Shows a natural instrument can be the hook. |
| Darude, "Sandstorm" | Trance | "One hard-hitting melody" looped; simplicity and repetition. |
| Porter Robinson & Madeon, "Shelter" | Future bass / synth-pop | Intro is a slimmed-down drop on the same chords; the first drop arrives early (bars 9–16); a thinned, effected pre-drop leads into the final drop; final chorus keeps drums and bass while bringing the chorus chords back. Lesson: feature the hook early. |
| Goldie, "Inner City Life" (No. 12) | Drum & bass | Atmospheric pads and melody over fast breaks; melody survives high tempo. |
| Disclosure, "Latch" | UK garage-influenced house | Swung garage groove with a sung topline. |

**Common thread [synthesis]:** one short motif stated early and repeated with small changes; a groove that is clear within the first bars; contrast between full and stripped sections; harmony that lifts (minor moving toward its relative major, or bright major with 7ths/9ths); and a sound that is bright and open rather than dark.

---

## 3. Compositional and arrangement patterns of great EDM

### 3.1 Section geometry and bar counts

Standard club form: intro, build-up, drop, breakdown, second build-up, second drop, outro, with sections of 8, 16 or 32 bars. Builds are usually 8 or 16 bars (8 bars ≈ 15 s at 128 BPM). DJ intros and outros are often 16–32 bars of mostly drums.

**House rule:** Matt wants the beat by about the count of 8 (around 10–12 s), with only the pad before it. So our tracks use a short pad intro instead of a DJ intro.

Recommended short-form map for our ~1:30–2:00 daily tracks **[synthesis]**:

| Section | Bars | What happens |
|---|---|---|
| Pad intro | 4 (at 90 BPM) to 6 (at 128 BPM) | Pad and maybe soft strings only; drums enter at the next downbeat, ~9.5–11.5 s. |
| Groove / verse | 4–8 | Drums, bass and chords; hook teased in fragments. |
| Build 1 | 4 | Filter opening, rising energy, phrase-end fill; optional short pre-drop gap. |
| Drop 1 | 8 | Full groove, hook stated in full, kick + bass + hook on the downbeat. |
| Breakdown | 4 | Drums out or reduced; hook or chords on piano/strings; space. |
| Build 2 | 4 | Rebuild with a variation (new counter-line or harmony). |
| Drop 2 (lift) | 8 | Drop 1 plus one new element: harmony line, new bass rhythm, octave layer kept in the mid register, or added percussion. |
| Outro | 4 | Elements leave in reverse order; ends on a resolved chord with a clean tail. |

At 90–100 BPM, 4 bars ≈ 9.6–10.7 s, so the pad intro is 4 bars. At 120–128 BPM, 4 bars ≈ 7.5–8 s, so use 5–6 bars or a 4-bar intro plus a pickup so the drums land near 10–12 s. Always check the actual drum entry time in seconds after rendering.

### 3.2 Energy and tension–release curve

- Energy is shaped by **adding and removing layers**, filter opening/closing, and density, not by loudness alone.
- The build removes low end and adds motion (riser, fill) so the drop's return of kick and bass feels like release.
- The breakdown is the emotional low point and the place for the hook in its purest form (as the vocal in "Levels" sits in the breakdown).
- The second drop should be the peak, reached by adding rather than by getting louder.
- "Shelter" shows the value of an **early hook**: listeners hear the main idea within the first sections.

### 3.3 Harmonic movement and voicings

- Minor progressions that lift toward the relative major: i–III–VII–VI ("Levels"), i–VI–III–VII, VI–VII–i (trance).
- Bright major progressions with colour tones: I–V–vi–IV variants, maj7, add9, 9ths; sus2/sus4 for motion inside a held chord.
- Extended chords (add9, sus4) "add colour without completely changing the underlying progression" and leave room for the melody.
- Voicing: keep chord voices in the middle register (trance guidance: roughly A3–C5), keep the top voice fairly still across inversions, and let the sub own the root below.
- One progression can run through most of the track (four-chord loops are common); change comes from voicing, rhythm and instrumentation.
- Dorian gives a brighter minor colour than natural minor.

### 3.4 Hook construction

- Short motif (1–2 bars), repeated, built from a small set of notes; "Sandstorm" loops one melody.
- Repeated-note figures and stepwise motion are easy to remember.
- State the hook early, even in a reduced form.
- Rule of three: play an idea twice, then vary it on the third pass.
- Keep the hook in a warm middle register **[house rule]**; sampled piano, Rhodes, nylon guitar, strings or flute carry it well.

### 3.5 Call and response

- Split the melody into a "call" phrase and an "answer" phrase, often with a gap between them.
- Differentiate the answer by instrument (piano answering a lead), register, or intensity.
- In our tracks, the answer can be a nylon guitar, Rhodes or strings line in the same middle register, never a high shrill synth.

### 3.6 Drop contrast and the second drop

- Everything important arrives together on the drop downbeat: kick, sub, bass and hook.
- Drop contrast comes from the breakdown before it: the bigger the strip-back, the bigger the return.
- The second drop changes something: a new layer, a switch-up halfway, a different bass rhythm, or a harmony part.

### 3.7 Ear candy and turnarounds

- Every 8-bar phrase end gets a small turnaround: a fill, a short reverse swell, a delay throw on the last note, a brief gap, or an element dropping out.
- Ear candy must not be rapid clicking or ticking **[house rule]**. Use soft fills (toms, congas, brushed snare), reversed chords, and delay throws.

### 3.8 Intro and outro

- Intro: pad only, then drums early **[house rule]**.
- Outro: mirror the intro by removing layers; end on the tonic chord; clean tail with no truncation.

---

## 4. Sound profile and mix patterns

### 4.1 Spectral balance and target zones

Measured shares of spectral energy (Freshly Baked Studios, 319,496 tracks):

| Genre | Brightness (spectral centroid, Hz) | Bass 60–250 Hz | Mids 500 Hz–2 kHz | Above 4 kHz |
|---|---|---|---|---|
| Dance / EDM | 3,291 | 13% | 22% | 37% |
| House | 3,102 | 16% | 20% | 37% |
| Electronic | 3,007 | 15% | 22% | 35% |
| Pop | 2,770 | 14% | 27% | 29% |
| Ambient | 1,222 | 21% | 27% | 11% |

Takeaway: bass share is nearly constant across genres; the top end defines the genre. For a bright EDM profile, keep presence (4–8 kHz) and air (above 8 kHz) alive with open hats-free brightness sources: airy pads, string sheen, gentle high shelf, bright reverb tails. Avoid harshness by keeping leads in the mid register and softening sharp attacks.

Frequency roles (TrackScore guide): sub 20–60 Hz (felt weight), bass 60–250 Hz (kick body, bass fundamentals), low-mids 250–500 Hz (warmth; excess here causes mud), mids 500 Hz–2 kHz (lead and melody clarity), upper mids 2–6 kHz (attack, snare snap), highs 6–16 kHz (brightness).

### 4.2 Sub, bass and kick architecture

- One owner of the deepest octave: a clean, centred sine or lightly saturated sub following the chord roots.
- Kick tuned to the key where possible; kick and bass separated by timing (offbeat bass, or bass notes that start after the kick transient) and by ducking.
- Mid-bass layer with harmonics (filtered saw, saturated layer), high-passed so it does not add a second sub, so the bassline is audible on small speakers.
- Check polarity and alignment in mono.

### 4.3 Mid-range clarity and warmth

- Put chords (Rhodes, supersaw bed, strings) in the middle register and leave the hook's register clear.
- Control 250–500 Hz build-up; cut mud rather than boosting everything.
- Warmth from sampled instruments and gentle saturation, not from dark filtering.

### 4.4 Stereo field and mono-safe lows

- Sub, kick and bass fundamentals centred and mono below ~120 Hz **[house rule]**.
- Width from detuned supersaws, stereo sampled strings, panned arpeggios, and stereo reverb/delay; check mono compatibility.
- Our past renders measured side energy below 120 Hz around −30 dB relative, a useful internal reference.

### 4.5 Transient control

- Soften sharp kick and piano attacks that trigger click detections (a recurring fix in our earlier renders).
- Use short fades (a few ms) on every note start and end.
- No rapid hats, clicks or ticks **[house rule]**; use soft shakers, brushed snares, congas or toms for motion.

### 4.6 Saturation and harmonic richness

- Gentle saturation on bass mid-layer, chords and drum bus adds harmonics and perceived loudness without raising peaks.
- Keep the sub clean.

### 4.7 Reverb and delay depth

- Shared reverb glues layers; pre-delay keeps the hook clear.
- Tempo-synced delay (dotted eighth or quarter) on the hook adds depth; filter delay returns so they don't pile up.
- Breakdowns can use longer tails; drops stay tighter.

### 4.8 Loudness and dynamics

- Commercial dance/EDM median −8.7 LUFS, house −9.1 LUFS; our house target is about −16 to −18 LUFS with true peak ≤ −1 dBTP **[house rule]**.
- Keep internal dynamics: breakdowns quieter than drops. Our earlier section readings show drops a few LU louder than intros and breakdowns, which is the right shape.
- Limit with look-ahead; check true peak after MP3 encoding.

---

## 5. Trending 2025–2026 hallmarks vs. all-time classics

| Dimension | Timeless (classics) | Fresh right now (2025–2026) | What we take for daily tracks |
|---|---|---|---|
| Groove | Four-on-the-floor house and disco; steady trance pulse | Swung, syncopated UK garage / 2-step and speed garage grooves; rolling basslines | Keep a clear early beat; borrow swing and syncopation, but with soft percussion instead of clicking hats |
| Tempo | ~120–130 house, ~138 trance, ~174 DnB | Editorial lists cluster at 126–139 BPM (median 132) | 100–128 BPM works for melodic tracks; try 128–134 for garage/house flavours when the groove stays soft |
| Harmony | Minor lifting to relative major; disco major 7ths | Melodic house and trance revivals; bright, emotional progressions | 7th/9th chords, lifting progressions |
| Hook | One repeated motif, often vocal | Familiar, nostalgic hooks and replayed older vocals; instrument-led writing (plucks, pads, arps, leads up 14%) | Original mid-register hook on sampled instruments, stated early |
| Sound palette | Filtered disco loops, supersaws, pianos | Speed-garage organ-like bass, garage chords, French-house filtering, liquid DnB atmospheres | Warm filtered chords, sampled piano/strings/Rhodes, mono sub |
| Mood | Euphoric or soulful | Shift toward euphoric, emotionally charged music over dark industrial sounds | Bright, open, energetic **[house rule]** |
| Arrangement | Long builds in trance/progressive | Early hooks for short attention spans and clips | Short pad intro, early drums, early hook statement |
| Declining | — | Tropical house, future house, future bass, big room, trap losing search share | Borrow their techniques (sidechained chords, half-time feel) without making them the identity |

---

## 6. Concrete recreation techniques for the sample-lab pipeline

**Pipeline facts.** `/workspace/skill-library/sample-lab` renders from a per-track folder (for example `edm-inspiration/2026-12-27/`) with `recipe.json` (key, bpm, bars, `drumsIn`, `chordsBar`, `sections`, `supersaw`, `levels`, `master`), `render.py` (numpy/scipy DSP: supersaw chords, filter sweeps, duck curves, FDN reverb, ping-pong delay, mid/side helpers), `sfmidi.py` (writes MIDI and renders FluidSynth with FluidR3_GM sampled instruments), and `mp3check.py`. Stats land in `track.wav.stats.json` (LUFS, true peak, click scan, section LUFS, side level below 120 Hz). Run with `/home/box/audio-tools/bin/python`.

### 6.1 Step-by-step daily recipe

1. **Trend pick.** Choose one trending lane (for example speed garage / UK garage groove, melodic house, French-house filtered chords, trance revival, liquid DnB, progressive house revival) and note the reference traits, not the reference audio.
2. **Tempo and key.** Pick BPM from the lane; pick a key that lets the hook sit around A3–E5 on the chosen sampled instrument.
3. **Harmony.** Write an original 4-chord loop with 7ths/9ths; voice chords in the middle register; sub plays roots.
4. **Hook.** Write a 1–2 bar motif with fixed pitches, repeat it, answer it with a second phrase on another sampled instrument; no pitch bend, vibrato drift or random note choice.
5. **Arrangement map.** Lay out the short-form map in section 3.1; set `drumsIn` so drums enter at ~10–12 s; verify in seconds after render.
6. **Drums.** Soft kick tuned near the key, soft snare/clap on the backbeat (or beat 3 for half-time), soft shaker/congas/toms for motion; no hi-hat streams; fills at phrase ends.
7. **Bass.** Mono sine sub plus a warm mid layer high-passed above the sub; offbeat or syncopated pattern; duck to the kick with a smooth curve.
8. **Chord bed.** Sampled Rhodes/strings plus a softly filtered, statically detuned supersaw bed; sidechain lightly to the kick.
9. **Transitions.** Phrase-end turnarounds, filter opening into builds, a short gap before drops, reversed chord swell instead of noisy risers.
10. **Space.** Shared reverb with pre-delay; tempo-synced filtered delay on the hook.
11. **Mix and master.** Mono below 120 Hz, gentle saturation, high-shelf air for brightness, loudness normalize to about −17 LUFS, limiter ceiling leaving true peak ≤ −1 dBTP after MP3.
12. **Checks.** Click scan = 0, true peak, LUFS, side <120 Hz level, drum entry time, hook register (highest hook note ideally ≤ E5, never a shrill high lead), section loudness curve.
13. **Revisions.** At least 5 documented revisions, each naming the skill used and what changed; then judge review (10 improvements); then one final iteration verifying all 10.

### 6.2 House rules checklist (must pass every day)

| Rule | Check |
|---|---|
| Drums enter early (~10–12 s), pad only before | `drumsInSec` in stats between ~9 and ~12 s |
| Steady, fixed melody pitches | No pitch automation or random note selection on melody tracks |
| Warm mid-register leads or natural sampled instruments | Hook on piano, Rhodes, strings, nylon guitar, flute; no high saw leads |
| Bright, open, energetic mix | Not dark or muddy; check spectral tilt and low-mid build-up |
| Mono lows below 120 Hz | Side level below 120 Hz strongly negative |
| Loudness ~−16 to −18 LUFS | Integrated LUFS in range |
| True peak ≤ −1 dBTP | Check WAV and MP3 |
| Zero rapid clicking/ticking textures | Click scan 0 and listening check for hat/tick patterns |

### 6.3 Technique notes per pattern

- **Early drums with pad intro:** 4 bars of pad at 90–100 BPM ≈ 9.6–10.7 s; at faster tempos extend the pad intro to 5–6 bars.
- **Garage swing without clicks:** apply swing to soft shaker/conga subdivisions and chord stabs; keep kick and snare on the grid; use soft percussion rather than hi-hats.
- **Speed-garage bass:** rolling, organ-like mono bass with light saturation on the mid layer; keep the sub clean.
- **French-house flavour:** filter sweeps on chord loops (low-pass opening over phrases), strong but smooth pump; sampled disco-style chords (Rhodes, strings) instead of copyrighted samples.
- **Trance revival flavour:** lifting minor progressions with 9ths, rolling offbeat bass, wide supersaw chords kept soft on top, hook on piano or strings in the middle register.
- **Liquid DnB flavour:** ~170–174 BPM two-step break with softened drums, warm pads, piano or strings hook; half-time feel keeps it relaxed.
- **Second-drop lift:** add a harmony line a third or sixth away within the middle register, or change the bass rhythm.
- **Pitch stability:** use static detune for width; avoid chorus/vibrato depths that audibly bend pitch on the hook; LFOs on filters, not pitch.

---

## 7. Essential EDM skill taxonomy for the library overhaul

**Current state (snapshot, Dec 28, 2026).** `LIBRARY.json` lists 401 entries and 396 skill records, but only 77 distinct skill names, so many skills are repeated across entries. The consolidated `skills/` folder holds 26 music skill documents (about 4,350 lines) plus two pipeline helpers, and most music entries are tagged `cinematic-hybrid-synth`, reflecting the earlier ambient/cinematic focus. Overlap is heaviest around pads (48 skill records mention pads), arrangement (52), ambient material (55), drums (39), bass (26) and stereo (25). The overhaul should merge these into the pillars below, keep non-music skills separate, and retire duplicates.

| # | Pillar | Must cover | Existing skill docs to merge from |
|---|---|---|---|
| 1 | Trend research and reference analysis | Pick a trending lane, extract traits (tempo, groove, harmony, palette, arrangement) without copying audio | (new; workflow notes) |
| 2 | EDM arrangement and energy curve | Short-form map with early drums, 8-bar phrases, builds, drops, breakdown, second-drop lift, outro | arrangement-loop-to-song-build-drop, arrangement-ambient-cinematic-score (EDM-relevant parts) |
| 3 | Harmony and chord voicing | Progressions that lift, 7ths/9ths/sus, mid-register voicings, voice leading | harmony-chords-voicing-and-slow-motion |
| 4 | Hook and melody writing | Motifs, repetition and variation, call and response, fixed pitches, mid-register range | scales-modes-and-melody-writing |
| 5 | Drum groove programming | Genre patterns (four-on-the-floor, half-time, 2-step, DnB two-step), swing, ghost notes, fills; no clicking hats | drum-groove-programming-swing-and-ghosts, generative-rhythm-euclidean-polyrhythm |
| 6 | Drum sound design | Kick tuning, soft snare/clap, percussion, hybrid layering, transient softening | drum-synthesis-and-hybrid-percussion |
| 7 | Bass and low-end architecture | Mono sub, mid-bass harmonics, kick–bass separation, tuning, phase | bass-design-sub-reese-808-and-layering |
| 8 | Sidechain and ducking | Kick-triggered curves for bass, chords, pads; pump depth by section | sidechain-ducking-per-element |
| 9 | Chord beds and pads | Supersaw beds with static detune, warm pads, filter movement without pitch wobble | pad-supersaw-unison-detune-width, wavetable-and-vector-morph-pads, pad-phaser-notch-comb-movement |
| 10 | Sampled natural instruments | FluidSynth/FluidR3_GM piano, Rhodes, strings, nylon guitar, flute, harp; velocity and register control | synth-strings-choir-ensemble-layers, physical-modeling-plucks-strings-resonators |
| 11 | Synthesis colour | Filters, FM/plucks, modulation routed to timbre not pitch | filter-types-and-resonance-design, fm-pm-phase-distortion-sync-synthesis, modulation-lfo-envelope-random-routing |
| 12 | Transitions and turnarounds | Phrase-end fills, filter builds, reversed swells, pre-drop gaps, impacts | risers-impacts-transition-fx |
| 13 | Space: reverb and delay | Shared reverb, pre-delay, tempo-synced filtered delays, depth by section | reverb-delay-space-and-shimmer, granular-and-spectral-texture-design (FX uses only) |
| 14 | Stereo image and mono-safe lows | Width on sides, mono below 120 Hz, mono compatibility | stereo-width-haas-midside-mono-safe |
| 15 | Mix balance, brightness and warmth | Gain staging, EQ zones, low-mid mud control, saturation, air and brightness | mix-eq-gain-staging-and-balance, brightness-and-air-at-the-source |
| 16 | Mastering and quality checks | LUFS target, true peak, click scan, drum-entry time, hook register, MP3 check, revision log | sample-lab engine metrics; QUALITY.md / TARGET.md |
| 17 | Feedback integration | Read Matt's 1–5 form scores and comments plus judge notes; turn them into changes for the next track | (new) |

Keep but separate from the EDM core: generative ambient/soundscape skills, brainwave/isochronic layers, vocoder/voice FX (useful only if a track needs vocal-like texture), and all non-music topics.

---

## 8. Sources

- Beatportal, "Chart Toppers: Beatport's Top-Selling Tracks, Artists and Labels of 2025" (Dec 15, 2025): https://www.beatportal.com/articles/1221078-chart-toppers-beatports-top-selling-tracks-artists-and-labels-of-2025
- Four Four Magazine, "Garage, Tech-House, and Trance Are Dominating 2025, According to SoundCloud Data" (Mar 31, 2025): https://fourfourmag.com/garage-tech-house-and-trance-are-dominating-2025-according-to-soundcloud-data/
- EDM.com, "New Splice Report Outlines Electronic Music Production Trends Heading Into 2027" (Oct 20, 2026): https://edm.com/industry/splice-electronic-music-trend-report-2027/
- Time To House, "Speed Garage Is Back: 2026's Fastest Riser After Afro House" (Jun 23, 2026): https://timetohouse.com/en/articles/speed-garage-2026-revival
- Doubleclap, "Hugel Was Beatport's Best-Selling Artist of 2026" (Dec 12, 2026): https://doubleclap.dance/beatport-best-selling-2026/
- Guettapen, "Ce que Deezer, Spotify et Beatport disent de l'électro en 2026" (Dec 28, 2026): https://www.guettapen.com/2026/12/28/ce-que-deezer-spotify-et-beatport-disent-de-lelectro-en-2026/
- DJ Pool Records mirrors of Beatportal's 50 Best Tracks of 2025 and 2026 (BPM per track): https://djpoolrecords.com/beatport-beatportals-50-best-tracks-of-2025/ and https://djpoolrecords.com/beatport-beatportals-50-best-tracks-of-2026/
- Mixgraph, "EDM Genre BPM Chart — 58 Genres and Their Real Median Tempos": https://www.mixgraph.io/tools/edm-genre-chart
- Billboard, "Best Dance Songs of All Time: 100 Classics (Staff Picks)": https://www.billboard.com/lists/best-dance-songs-all-time
- Coda Music, "The Two-Beat Stagger That Drives Avicii's 'Levels'" (Aug 3, 2026): https://codamusic.me/articles/avicii-levels-progressive-house-offset
- EDMProd, "Song Analysis: Porter Robinson & Madeon – Shelter": https://www.edmprod.com/song-analysis-porter-robinson-madeon-shelter/
- EDMProd, "How to Write Better EDM Melodies with Call & Response" (Apr 8, 2025): https://www.edmprod.com/using-call-and-response/
- EDMProd, "The Art of Turnarounds: 9 Tricks for Better Transitions in EDM": https://www.edmprod.com/turnarounds/
- Jeff Dësantis, "Anatomy of a Drop: EDM Song Structure Bar by Bar": https://djjeffdesantis.com/knowledge-base/anatomy-of-a-drop/
- Myloops, "How to Write Uplifting Trance Chord Progressions That Actually Lift": https://www.myloops.net/how-to-write-uplifting-trance-chord-progressions
- Myloops, "How Loud Should Your Electronic Music Master Be?": https://www.myloops.net/how-loud-should-an-electronic-music-master-be
- DLK Soulful EDM, "What Makes a Melodic EDM Drop Actually Work?" (Oct 2, 2026): https://dlksoulfuledm.com/what-makes-a-melodic-edm-drop-actually-work/
- Zynthion, "How to Make UK Garage: Step-by-Step Guide": https://www.zynthion.com/guides/how-to-make-uk-garage
- NITELIFE Audio, "Classic Techniques: The Filtered Disco Loop": https://nitelifeaudio.com/classic-techniques-the-filtered-disco-loop/
- Burnt House, "How to Mix Kick and 808: Low-End, Phase & Sidechain": https://burnt-house.com/kick-808-bass-mixing-phase-frequency-arrangement/
- Freshly Baked Studios, "Tonal Balance by Genre: We Measured 319,496 Tracks (2026 Data)": https://freshlybakedstudios.com/blog/tonal-balance-by-genre
- Freshly Baked Studios, "Average LUFS by Genre: We Measured 314,876 Tracks (2026 Data)": https://freshlybakedstudios.com/blog/average-lufs-by-genre
- TrackScore, "Frequency Balance in Electronic Music": https://trackscore.ai/blog/frequency-balance-electronic-music
- LANDR, "Algorithmic Composition: How to Make Rule-Based Music": https://blog.landr.com/algorithmic-composition/
- Internal: `/workspace/skill-library/LIBRARY.json`, `skills/`, `sample-lab/edm-inspiration/2026-12-27/` (pipeline and stats format), `research/song-structure.md`.
