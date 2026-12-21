
import json, os
R='/workspace/skill-library'
B="2026-12-21-synth-youtube-skill-hunt"
def src(v,title,note,sid):
    return {"kind":"youtube-transcript","video_id":v,"url":f"https://www.youtube.com/watch?v={v}","title":title,"transcript":"youtube-provided","transcript_note":note,"batch":B,"distilled_path":f"distilled/{v}/agent-skill-{sid}.json"}
def S(n,a,t,e): return {"n":n,"action":a,"tool":t,"expect":e}
skills={}

sid="punchy-bass-shared-envelope-filter-and-phase-distortion-fifth-osc"
skills["DG8mZi4mlUM"]=(sid,{
 "schema_version":"1.0","id":sid,
 "name":"Punchy synth bass: one pluck envelope drives amp, resonant filter and oscillator-2 phase distortion, with a +7 semitone phase-distorted second oscillator",
 "goal":"Build a punchy, short synth bass from an init patch by turning a sine into a bright saw with phase distortion, thickening it slightly with a fractal/stacked-saw amount, routing both oscillators through a gentle 1-pole low-pass, tuning oscillator 2 up a fifth (+7) and lowering its level, then using ONE percussive envelope (attack 0, moderate decay, sustain 0, short release) for the amplifier and also as the modulation source for the filter cutoff (closed cutoff, moderate resonance) and for oscillator 2's phase distortion, so the attack is bright and snappy and the note dies quickly. Delta vs existing punchy-bass variants: the same envelope simultaneously modulates filter cutoff and a second oscillator's phase-distortion amount.",
 "domain":"cinematic-synth",
 "source":src("DG8mZi4mlUM","Create a punchy synth bass patch – Synth Masterclass","YouTube auto-generated English track (auto-target-original-audio); pot values are on the demonstrated synth's 0-128-style scale and are given as relative settings.",sid),
 "prerequisites":["A synth with two oscillators, phase distortion (or a similar waveshaper that turns a sine toward a saw), a low-pass filter with resonance, an amp envelope, and a modulation matrix that can route an envelope to filter cutoff and to phase-distortion amount","Ability to start from an initialized patch"],
 "inputs":[{"name":"init_patch","type":"synth-patch","description":"Initialized synth patch (default sine), delay/FX off","required":True},{"name":"bass_note_range","type":"midi","description":"Low-register notes for auditioning the bass","required":False}],
 "outputs":[{"name":"punchy_bass_patch","type":"synth-patch","description":"Short, punchy bass with bright attack and fifth-tuned second oscillator"}],
 "constraints":[
  "Use one shared percussive envelope (attack 0, sustain 0) for amp, filter cutoff and oscillator-2 phase distortion so the brightness decays with the note.",
  "Oscillator 2 is tuned +7 semitones (a fifth) above oscillator 1 and kept quieter than oscillator 1.",
  "Keep the filter cutoff closed at rest so the envelope provides the punch; resonance moderate (about 40% of range in the demo).",
  "Pitch stays steady (no pitch modulation or wobble) in this recipe.",
  "Pot values quoted are relative positions on the demonstrated synth's scale (e.g. 0-128); translate proportionally to your synth.",
  "Portable signal-flow recipe; not affiliated with u-he, Computer Music or any synth vendor. Do not copy proprietary preset names."
 ],
 "steps":[
  S(1,"Initialize the synth and switch off any delay/FX so you start from the default sine.","Synth init","Plain sine tone, no FX tail"),
  S(2,"On oscillator 1, raise phase distortion fully (demo: 100) so the sine becomes a bright sawtooth.","Osc 1 phase distortion","Bright saw-like waveform"),
  S(3,"Thicken oscillator 1 slightly with a stacked/fractal saw mode at a very small amount (demo: sawtooth fractalize at 0.08).","Osc 1 fractalize/stack","Slightly thicker saw without obvious detune beating"),
  S(4,"Insert a gentle one-pole (6 dB/oct) low-pass filter between the oscillators and the amplifier (reroute osc 1 output into the filter input, filter output to the amp).","Filter routing","Filter in the signal path"),
  S(5,"Route oscillator 2 into the same filter, tune it +7 semitones, apply phase distortion around 60% (demo: 61), and lower its level to about a third (demo: 35).","Osc 2 + mixer","Audible fifth harmonic colour at lower level"),
  S(6,"Set the amp envelope (envelope 1) percussive: attack 0, decay 36, sustain 0, release 30 (demo scale) so notes are short.","Amp envelope","Short, punchy notes with no sustain"),
  S(7,"Patch envelope 1 to the filter cutoff modulation at a strong amount (demo: 116); set filter gain up (demo: 40), cutoff to 0 (closed) and resonance to about 49.","Mod matrix -> filter","Envelope opens the resonant filter on each attack; punchier"),
  S(8,"Patch envelope 1 a second time to oscillator 2's phase-distortion modulation amount (demo: 60) so the fifth oscillator's brightness also snaps on the attack.","Mod matrix -> osc 2 PD","Attack has extra bite and movement; decays to a short bass note")
 ],
 "verification":[
  "Each note starts bright/snappy and decays quickly to silence (sustain 0)",
  "Bypassing the envelope-to-filter routing noticeably reduces the punch",
  "Oscillator 2 audibly adds a fifth colour without dominating oscillator 1",
  "No pitch wobble or sustained ringing; notes stay short"
 ],
 "tags":["bass","punchy-bass","phase-distortion","envelope-modulation","filter-envelope","fifth","sound-design","portable-synth"],
 "curriculum_ids":["cinematic-synth"],
 "mcp_resource":f"skill://{sid}"})

sid="drum-layering-missing-piece-transient-tail-phase-check"
skills["UCIIQJSGw3w"]=(sid,{
 "schema_version":"1.0","id":sid,
 "name":"Layer drums by adding the missing piece: borrow a kick transient or clicky hat, high-pass and shorten texture layers, add snare noise tail, clap width, pre-snare whip and foley, then resample",
 "goal":"Layer kicks and snares deliberately by first deciding what the main hit is missing (front-edge attack, brightness/air, tail, width, character) and adding only a layer that supplies it: cut a transient from a punchier kick, add a stompy wide texture with its lows removed and length matched, or a clicky closed hat on the front edge; build snares from a high-passed noise tail, a tightened bright clap for width, a pre-snare placed slightly early for a whip-in, and chopped foley; carve lows and overlapping content from each layer, trim/fade tails, then resample the stack to one custom hit. Delta vs existing drum variants: the 'missing piece' selection rule plus phase-cancellation diagnosis when two body-heavy kicks are stacked, and the off-zero-crossing sampler start trick for extra kick click.",
 "domain":"cinematic-synth",
 "source":src("UCIIQJSGw3w","How to Layer Drums Like a Pro","YouTube auto-generated English track (auto-target-original-audio).",sid),
 "prerequisites":["A DAW with audio editing (cut, fade), EQ/high-pass, pitch shifting, a sampler, and audio resampling/bounce","A main kick and snare plus candidate layer samples (other kicks, hats, claps, noise, foley)"],
 "inputs":[{"name":"main_drum_hit","type":"audio","description":"Kick or snare to improve","required":True},{"name":"candidate_layers","type":"audio[]","description":"Other drum hits, hats, claps, noise or foley recordings","required":True},{"name":"missing_quality","type":"string","description":"What the main hit lacks: attack/click, air, tail, width, character","required":False}],
 "outputs":[{"name":"layered_drum","type":"audio","description":"Resampled custom kick or layered snare with added attack, tail, width or character"}],
 "constraints":[
  "Add a layer only to supply something the main hit is missing; stacking near-identical layers mostly just adds loudness.",
  "Do not stack two body-heavy kicks without checking phase; if the low end becomes slappy/wobbly, high-pass one of them.",
  "High-pass layers that are not meant to supply low end, and keep carving lows as layers accumulate.",
  "Fade in layers whose front edge would clutter the main transient; shorten layers that hang past the main hit.",
  "Starting a sample away from a zero crossing adds a click; use deliberately and only for attack.",
  "Keep rapid clicking textures restrained (listener preference): a single clicky layer for attack, not repeated clicks.",
  "Portable DAW editing recipe; not affiliated with EDMProd or any sample vendor. Do not rely on named sample packs."
 ],
 "steps":[
  S(1,"Decide why you are layering: identify the missing piece (e.g. dull kick needs front-edge attack/brightness/air; body-only snare needs a tail).","Listening","A clear target quality for the new layer"),
  S(2,"Kick transient: pick another kick with a good front edge, cut out only its transient, fade the cut edge, and align it with the main kick.","Audio edit","Kick gains a clearer attack/click"),
  S(3,"Optionally add light saturation to the layered kick to glue the layers together, only if it improves the sound.","Saturation","Layers feel like one hit"),
  S(4,"Kick texture: add a stompy, wide, dirty sample; remove its lows to avoid low-end conflict, shorten it to match the kick length, and fade its front so the transient stays clean; lower its level if too loud.","EQ + edit","Extra body/character without mud or transient smear"),
  S(5,"Phase check: if two body-heavy kicks are layered and the sum looks/sounds slappy, rumbly or wobbly (phase cancellation/addition rotating), EQ out the low end of one kick and re-check the resampled waveform.","EQ + resample","Low end stable, little cancellation"),
  S(6,"Kick click alternative: layer a small clicky closed hat on the front edge; optionally trim its tail and adjust its pitch and volume.","Audio edit + pitch","More front-edge texture"),
  S(7,"Kick click via sampler: load the kick into a sampler and start playback slightly away from the zero crossing to add a click (combine with the hat layer if wanted).","Sampler start point","Added click at the kick attack"),
  S(8,"Snare tail: add a noise/snare source, EQ out its low tone so only the top-end noise tail remains, and layer it.","EQ","Snare gains a splashy noise tail"),
  S(9,"Snare width: add a clap layer (a drum-synth clap varies slightly each hit and splashes left/right); reduce sloppiness, raise tuning for brightness, shorten decay, since only crispness is needed.","Clap synth/sample","Brighter, wider, crisp snare"),
  S(10,"Pre-snare: bounce the layers and move a layer slightly ahead of the main snare so it whips up into the hit; fade part of its attack if it conflicts with the main transient.","Audio edit","Snare feels like it whips into the hit"),
  S(11,"Character: chop an interesting foley moment, fade its edge, shorten, adjust level, and move its attack slightly back from the front edge; remove low junk, optionally boost around 10 kHz, and high-pass the original snare.","Audio edit + EQ","Extra character without low buildup"),
  S(12,"Trim loud/long tails (cut and fade); for a heavy snare with good tail but unwanted front slap, cut off its front edge, pitch it up slightly for tightness, and combine it with a rimshot-style snare that supplies the knock.","Audio edit","Balanced tail and attack"),
  S(13,"Resample the finished kick stack to a new audio track (input = kick) and use the single custom hit, turning off the old layers.","Resampling","One reusable custom drum sample")
 ],
 "verification":[
  "Each added layer audibly contributes a missing quality rather than just loudness",
  "Resampled kick waveform shows no severe phase-cancellation dips in the low end",
  "Layer tails do not hang noticeably past the main hit; fronts do not blur the transient",
  "No low-frequency buildup from layers (layers not supplying lows are high-passed)"
 ],
 "tags":["drums","drum-layering","kick","snare","transient","phase-cancellation","foley","resampling","punch"],
 "curriculum_ids":["cinematic-synth"],
 "mcp_resource":f"skill://{sid}"})

sid="prerise-announce-next-block-from-bounced-drums-bass-pad"
skills["Ac7KGO6FXYU"]=(sid,{
 "schema_version":"1.0","id":sid,
 "name":"Glue 16-bar blocks: bounce the upcoming drum groove, bass or pad, place it in the break before the next block and fade it in so the next section sneaks in",
 "goal":"Make the join between arrangement blocks (often 16 bars) feel seamless by announcing the next block's material early: export the upcoming full drum groove (soloed, impacts/crashes off, normalize off), place it in the preceding break ending where the groove stops, and automate a filter/EQ from closed to open so it sneaks in rather than appearing suddenly; likewise bounce a sustained version of the upcoming bass (amp and filter envelopes opened fully) to fill 2-4 bar gaps, and bounce a long, flat, heavily reverbed pad/lead shot (arp/modulation/gating bypassed, long decay, 100%-wet large reverb in the chain, decay ~16 bars) to announce the next block's melodic flavour. Keep these pre-rise elements plain, add a short reverb so hard cuts are not abrupt, and optionally reverse them (consolidate first, rebalance level) especially for upcoming vocals. Delta vs existing transition variants: pre-announcing the actual next-section drums/bass/pad as faded-in 'pre-risers' rather than generic risers.",
 "domain":"cinematic-synth",
 "source":src("Ac7KGO6FXYU","Psytrance Transitions (Drops, BuildUp) - Full-On Tutorial Ableton","YouTube auto-generated English track (auto-target-original-audio).",sid),
 "prerequisites":["A DAW arrangement organized in blocks (e.g. 16 bars) separated by breaks","Ability to solo and export/bounce tracks to audio","A filter or EQ with automation, fades, and a large reverb"],
 "inputs":[{"name":"upcoming_drum_groove","type":"midi/audio","description":"Full drum groove of the next block","required":False},{"name":"upcoming_bass_patch","type":"synth-patch","description":"Bass of the next block","required":False},{"name":"upcoming_pad_or_lead","type":"synth-patch","description":"Pad/lead whose flavour should be announced","required":False},{"name":"break_section","type":"timeline-range","description":"Break before the next block where the pre-rise is placed","required":True}],
 "outputs":[{"name":"prerise_transition_elements","type":"audio","description":"Faded-in bounced drum, bass or pad elements that announce the next block"}],
 "constraints":[
  "Pre-rise elements should sneak in gradually (fade or filter opening), not appear suddenly.",
  "Keep pre-rise elements fairly plain: not too many automations, no crazy filter movement, huge delay or heavy gating.",
  "Export with normalize off so the bounce keeps its original loudness.",
  "Group and duplicate the instrument track before altering it into a pad/long-shot version so the original patch is preserved.",
  "Reverse works better after consolidating the clip.",
  "Portable DAW/arrangement recipe; not affiliated with Ableton, Xfer or any vendor."
 ],
 "steps":[
  S(1,"Identify the block boundary and the break before the next block (blocks are often 16 bars).","Arrangement view","Target break located"),
  S(2,"Drums: solo the upcoming full drum groove, turn off crash/impact hits that occur only at the start, and export the groove (e.g. 16 bars) at 24-bit with normalize off.","Export/bounce","Audio file of the full drum groove at original loudness"),
  S(3,"Place the bounced groove in the break, ending where the groove stops (before the fill), and automate an EQ/filter from closed to open so the groove sneaks in; a small fade-in also works. Start the opening slightly earlier if it should be audible sooner.","Automation","Drum groove of the next block rises in smoothly"),
  S(4,"If the pre-rise is too weak, raise the EQ output gain along the curve without exceeding the limit, and check it does not feel like the energy moves down.","EQ gain automation","Audible but smooth pre-rise"),
  S(5,"Soften the cut at the end of the pre-rise with a short reverb so it is not abrupt (unless an abrupt cut is wanted).","Reverb","Smooth end of the pre-rise"),
  S(6,"Bass: in the upcoming bass patch, set the amp envelope and filter to fully open/sustained (avoid the pluck falling away), bounce a long shot, place it across a 2-4 bar gap and fade it in as a bass riser that announces the bass.","Synth envelope + bounce","Sustained bass texture filling the gap"),
  S(7,"Pad/lead: group and duplicate the pad track; on the copy bypass arp/modulation/gating, lengthen envelope decay, lower cutoff if needed, insert a large reverb directly in the chain at 100% wet with long decay (around 16 bars) and extra width; play a long shot (e.g. 8 bars) and export.","Synth + reverb + bounce","Long, flat, reverbed pad shot"),
  S(8,"Align the pad shot's loudest point with the end of the short breathing gap before the next block and fade it in; boost ~2 dB or compress lightly if too quiet, and trim it straight if needed. Stretch/warp if the shot is too short.","Edit + fades","Next block's harmonic flavour announced early"),
  S(9,"Optional: consolidate then reverse the bounced element (reverse shortcut), and adjust its level (e.g. the reversed clip may be louder at one end); reversed atmospheres work well to introduce upcoming vocals. For FM sounds, bounce a very long sustained shot and fade it in like the bass.","Reverse + gain","Reversed pre-rise variant")
 ],
 "verification":[
  "Listening across the block boundary, the next section's drums/bass/pad are heard faintly beforehand and the join feels smoother",
  "The pre-rise sneaks in (no sudden appearance) and does not feel like a drop in energy",
  "Original instrument patches are unchanged (edits made on duplicates)",
  "Pre-rise elements are plain, without heavy gating or wild modulation"
 ],
 "tags":["arrangement","transitions","pre-rise","bounce","fade-in","drums","bass","pads","reverse","psytrance","cinematic"],
 "curriculum_ids":["cinematic-synth"],
 "mcp_resource":f"skill://{sid}"})

sid="reverb-freeze-overdub-size-sweep-riser-from-any-sound"
skills["nDBXNe8JKgI"]=(sid,{
 "schema_version":"1.0","id":sid,
 "name":"Turn any sound into a riser with one reverb: freeze with overdub (cut off) so it builds, then automate reverb size from high to low",
 "goal":"Create a wide rising transition from any source (keys loop, vocal, drum beat) using a single algorithmic reverb: disable input filter, early reflections, diffusion and chorus, set pre-delay to minimum and stereo width to maximum, engage Freeze with its Cut option OFF so new input keeps being added and the frozen tail grows louder, set size smoothing to slow or fast (not none) to avoid crackle/artifacts while size changes, then automate the Size parameter from high to low over the riser length (the size change re-pitches the reverb). Optionally run 100% wet, automate dry/wet, fade the dry signal out, and follow with EQ, phaser or filter moves. Delta vs existing riser/freeze variants: using freeze-with-overdub build-up plus a smoothed size sweep inside one reverb as the riser engine.",
 "domain":"cinematic-synth",
 "source":src("nDBXNe8JKgI","Turn ANY Sound into a Riser with ONE Effect in Ableton Live 11","YouTube auto-generated English track (auto-target-original-audio).",sid),
 "prerequisites":["Any source audio or loop to turn into a riser","An algorithmic reverb with Freeze (hold) that can keep accepting input while frozen (overdub), a Size control, and ideally smoothing for size changes","Automation lanes in the DAW"],
 "inputs":[{"name":"source_sound","type":"audio","description":"Keys loop, vocal, drum beat or other sound","required":True},{"name":"riser_length","type":"bars","description":"How long the rise should last","required":False}],
 "outputs":[{"name":"riser","type":"audio","description":"Wide rising transition derived from the source sound"}],
 "constraints":[
  "Freeze 'Cut' must be OFF so new input keeps feeding the frozen reverb and it builds in level; with Cut on, the freeze only holds the last reverberated part.",
  "Set size smoothing to slow or fast; with no smoothing, changing size produces crackly artifacts.",
  "Size is automated from high to low over the riser duration.",
  "Requires a reverb whose freeze can overdub; map to the nearest equivalent if the DAW reverb differs.",
  "Portable FX recipe; not affiliated with Ableton or any vendor. Do not depend on downloadable racks."
 ],
 "steps":[
  S(1,"Insert an algorithmic reverb on the source track.","Reverb","Reverb available on the source"),
  S(2,"Turn off the input filter, early reflections, diffusion network and chorus; set pre-delay to minimum and stereo width to maximum (adjust width later to taste).","Reverb settings","Plain, wide reverb"),
  S(3,"Audition the Size control: moving it produces a re-pitching effect in the reverb; set size smoothing to slow or fast so the change is smooth instead of crackly.","Reverb size + smoothing","Smooth re-pitching as size moves"),
  S(4,"Turn the Freeze Cut option off, then engage Freeze: new input is continuously added to the frozen reverb, which gets louder over time.","Reverb freeze","Frozen tail builds in level"),
  S(5,"Show automation for Size and draw it from high to low across the desired riser length.","Automation","Rising sound over the riser"),
  S(6,"Optional: set the reverb 100% wet for reverb-only sound, automate dry/wet, and automate the dry level down so the dry signal fades out over time.","Dry/wet + gain automation","Controlled blend of dry source and rising reverb"),
  S(7,"Optional: add EQ, phaser or filter after the reverb and automate e.g. EQ peak movement, phaser center frequency or filter cutoff to shape the riser.","EQ / phaser / filter","Shaped riser tone"),
  S(8,"Try the same chain on other sources (vocal, drum beat) to confirm it works on any sound.","Any source","Riser derived from each source")
 ],
 "verification":[
  "Frozen reverb level grows over time while the source plays (Cut off)",
  "Size sweep produces a smooth rise without crackle",
  "Riser is wide in stereo and ends at the intended transition point",
  "Technique works on at least one non-keys source"
 ],
 "tags":["riser","transition","reverb","freeze","automation","stereo-width","sound-design"],
 "curriculum_ids":["cinematic-synth"],
 "mcp_resource":f"skill://{sid}"})

sid="reverse-reverbed-first-note-preview-transition"
skills["2a6eIEKy0BM"]=(sid,{
 "schema_version":"1.0","id":sid,
 "name":"Preview the incoming part: record its first note through a mostly-wet reverb, reverse it, and place the swell right before the part enters",
 "goal":"Make a smoother transition into a new element (chopped vocal, guitar, etc.) by teasing it: isolate the first note of the part that is about to enter, route that track into a new audio track that has a reverb at about 90% wet (leaving a little transient), solo and record the note so the reverb tail is captured, trim, reverse the recorded clip (freeze/flatten if needed), place the reversed swell immediately before the part's entry, raise its level if quiet (demo: about +7 dB), and optionally stack other transition effects on top. Delta vs existing reverse-reverb variants: the swell is made from the first note of the upcoming part so it previews what is coming.",
 "domain":"cinematic-synth",
 "source":src("2a6eIEKy0BM","How to Create Smoother Transitions - Audio Sampling (Ableton Live tips)","YouTube auto-generated English track (auto-target-original-audio).",sid),
 "prerequisites":["A DAW with audio routing between tracks, recording/resampling, clip reverse, and a reverb","An arrangement where a new part enters at a section boundary or drop"],
 "inputs":[{"name":"incoming_part","type":"audio/midi-track","description":"The vocal, guitar or instrument about to enter","required":True}],
 "outputs":[{"name":"reversed_preview_swell","type":"audio","description":"Reversed reverbed first note leading into the incoming part"}],
 "constraints":[
  "Use the first note of the part that is about to come in, so the swell previews the upcoming sound.",
  "Keep the reverb mostly wet (about 90%) to preserve a little transient.",
  "Solo the source while recording so only it is captured.",
  "Watch for clipping when boosting the swell.",
  "Portable DAW resampling recipe; not affiliated with Ableton or any vendor."
 ],
 "steps":[
  S(1,"Find the transition point where the new part (e.g. chopped vocal or guitar) is about to enter, and identify the first note of that part.","Arrangement view","First note of the incoming part located"),
  S(2,"Create a new audio track and set its input to the incoming part's track.","Track routing","New track receives the incoming part"),
  S(3,"Put a reverb on the new audio track at about 90% wet to keep a little of the transient.","Reverb","Mostly-wet reverb with slight transient"),
  S(4,"Solo the source, arm and record the new track while the first note plays, capturing the note plus reverb tail.","Recording/resampling","Recorded reverbed first note"),
  S(5,"Trim the clip/tail as needed, then reverse it; freeze and flatten if required to commit the reverse.","Clip reverse","Reversed swell rising into its end"),
  S(6,"Place the reversed swell directly before the incoming part's entry and raise its level if quiet (demo: about +7 dB), avoiding clipping.","Arrangement + gain","Swell leads smoothly into the part"),
  S(7,"Repeat for other incoming parts at other transitions and optionally stack additional transition effects on top.","Repeat","Cohesive transitions across the track")
 ],
 "verification":[
  "The swell audibly contains the timbre of the incoming part's first note",
  "The swell rises and ends where the incoming part starts",
  "Transition sounds smoother with the swell than without it",
  "No clipping on the boosted swell"
 ],
 "tags":["transition","reverse-reverb","resampling","preview","arrangement","vocals","guitar"],
 "curriculum_ids":["cinematic-synth"],
 "mcp_resource":f"skill://{sid}"})

sid="fm-feedback-operator-bass-half-sine-phase-invert-velocity"
skills["i5beLtKguRE"]=(sid,{
 "schema_version":"1.0","id":sid,
 "name":"Classic FM house bass from scratch: octave-split operator tuning, a detuned half-sine attack operator, strong feedback on the main modulator, and phase inversion of the last operators",
 "goal":"Recreate a solid, velocity-sensitive classic FM house/bass tone in any FM synth with operator feedback: choose an algorithm where the output carrier is modulated by a chain (e.g. carrier <- modulator with feedback <- modulator <- extra modulator), tune the lower pair of operators one octave below the upper pair (ratios 0.5 vs 1, or 1 vs 2), use sine waves except for the attack operator, which uses a half-sine (or a user wave drawn with the first three harmonics then every other harmonic, weaker fundamental), give that operator a shorter, sharper envelope and slight detune for a funky detuned punch at the start, give the main feedback modulator some sustain, set levels (carrier full, middle operators quieter, feedback modulator louder than them), add strong feedback to the main modulator, set the phase of the last operators to the inverted/50% position (or use invert) to match the character, add slight slow pitch LFO if desired, and route velocity to operator levels so low velocity is darker and high velocity brighter/spikier. Delta vs existing FM basics: operator feedback plus half-sine attack operator and operator phase inversion as tone-shaping controls for a bass.",
 "domain":"cinematic-synth",
 "source":src("i5beLtKguRE","How To Create The Most Famous House Bass Ever - Lately Bass / Solid Bass Tutorial","YouTube auto-generated English track (auto-target-original-audio).",sid),
 "prerequisites":["An FM synth with 3-4 operators, selectable algorithm, operator feedback (self-modulation), per-operator envelopes/levels, operator phase or invert, and velocity-to-level","Optional oscilloscope/spectrum analyzer for checking waveforms and harmonics"],
 "inputs":[{"name":"init_fm_patch","type":"synth-patch","description":"Initialized FM patch","required":True}],
 "outputs":[{"name":"fm_bass_patch","type":"synth-patch","description":"Solid, velocity-sensitive FM bass with feedback brightness and detuned attack punch"}],
 "constraints":[
  "Operator feedback makes a sine produce saw-like overtones; as the operator's level falls its self-modulation also falls, acting somewhat like a filter.",
  "Feedback scaling differs between FM synths (e.g. one synth's 100% feedback can be over the top); set by ear.",
  "Some wavetable synths offer FM but no operator feedback; use a dedicated FM engine with feedback.",
  "Pitch stays steady apart from an optional very subtle slow pitch LFO.",
  "Portable FM signal-flow recipe; not affiliated with Yamaha, Ableton, Native Instruments, Arturia or any vendor. Do not copy proprietary preset names or banks."
 ],
 "steps":[
  S(1,"Study feedback first: on a single sine operator (ratio 1), raise feedback; it adds saw-like overtones, and at very high feedback becomes noisy. With an envelope on that operator, falling level also reduces self-modulation, behaving somewhat like a filter.","FM operator feedback","Understanding of feedback as a brightness control"),
  S(2,"Pick an algorithm where the output carrier is modulated by a modulator that has feedback, which is modulated by another modulator, optionally with one more modulator feeding in (a 3-operator version also works). Turn off the synth filter if not needed.","FM algorithm","Carrier + modulator chain with feedback on the main modulator"),
  S(3,"Tune the lower operator pair one octave below the upper pair (ratios 0.5 vs 1, or 1 vs 2).","Operator ratios","Octave-split tuning"),
  S(4,"Use sine waves for the operators, but give the attack operator a half-sine wave; if unavailable, draw a user wave with the first three harmonics (fundamental a bit quieter, then rising) followed by every other harmonic. Give it a slightly sharper, shorter envelope and slight detune (a few cents).","Operator waveforms + envelopes","Funky detuned punch at the start of the note"),
  S(5,"Set rough envelopes: carrier and lower operators relatively snappy; give the main feedback modulator some sustain. Set levels: carrier full, the middle operators a bit quieter, the feedback modulator louder than those middle operators.","Envelopes + levels","Balanced FM bass body"),
  S(6,"Turn up feedback on the main modulator until the tone gains the characteristic brightness/edge; fine-tune envelopes and levels, since small changes have a big impact.","Feedback amount","Brighter, edgier bass"),
  S(7,"Adjust the phase of the last operators: moving phase to the inverted position (e.g. 50%, still a zero crossing but flipped) or using an invert option gets noticeably closer to the target character.","Operator phase/invert","Changed attack/tone from phase interaction"),
  S(8,"Optional: add a small, slow LFO on pitch for minor movement; ensure velocity controls operator levels so low velocity is darker/muffled and high velocity brighter and spikier.","LFO + velocity","Velocity-sensitive dynamics")
 ],
 "verification":[
  "Removing feedback makes the sound a plainer classic FM bass; restoring it adds the characteristic edge",
  "Changing the last operators' phase/invert audibly changes the tone",
  "Lower velocity plays darker, higher velocity brighter and spikier",
  "Attack has a short detuned punch from the half-sine operator"
 ],
 "tags":["bass","fm-synthesis","operator-feedback","phase","velocity","house","sound-design","portable-synth"],
 "curriculum_ids":["cinematic-synth"],
 "mcp_resource":f"skill://{sid}"})

for v,(sid,d) in skills.items():
    os.makedirs(f"{R}/distilled/{v}",exist_ok=True)
    p=f"{R}/distilled/{v}/agent-skill-{sid}.json"
    json.dump(d,open(p,'w'),indent=2,ensure_ascii=False); print(p)
rej={
 "tCpF60PppEI":"Advice-only composition lesson on near/far 'contrast' (presenter: 'That's not a tutorial... it's a lesson'); only action is ~10% reverb on one drum element plus a gear demo. No executable multi-step procedure.",
 "DIz67iurpXQ":"Resonant band-pass noise sweep risers/downlifters with ping-pong delay and 8-bar placement are already covered by transition-fx-from-track-material (noise riser/splash with resonant filter, ping-pong delay) and section-transition-toolkit; no distinct delta.",
 "3uxqqVfjY_o":"Thin Audacity loop guide: pick a selection whose start/end match, duplicate it after itself to test, export. Overlaps existing seamless-loop variants and adds no new procedure.",
 "lXCjhU-tlhE":"Audacity bake-in crossfade loop (overlap the start over the end, fade out/in, move the tail piece to the start, mix and render) duplicates existing seamless-music-loop 'tail moved to start' and ambience crossfade-seam variants.",
 "JgJWu1WUvTA":"Cut at a zero crossing, swap the two halves, crossfade the join, test by duplicating — already covered by ambience-loop-zero-crossing-start-guide-copy-reclaim-preceding-audio-crossfade-seam.",
 "BpM52m6sMZw":"Arrangement-first ambient build relies on the author's own generator apps and prepared presets; settings are deferred to a blog post and the spoken arrangement structure is not described procedurally. Promo/preset-driven, not a portable arrangement recipe.",
 "vFUCVuz5ATM":"Generic evolving pad (triangle + saw unison detune, slow attack/long release, LP filter, slow LFO on cutoff at subtle depth, chorus, reverb, HP/LP EQ) already covered by pad-supersaw-unison-detune-width; no distinct delta.",
 "wet_4jkw3b4":"Device-specific (OP-XY drum engine/maestro) exploratory layering demo with heavy hesitation; the portable idea (one layer with attack envelope, the other with decay envelope, staggered layers) is thin and overlaps existing drum-layering variants.",
 "xumKFl_gksg":"Basic three-oscillator bass (square + slightly detuned saw <=10 cents + sine sub, filter open, light chorus ~30 mix) is generic and covered by bass-design-sub-reese-808-and-layering; remainder is course promotion and a mod-wheel pitch-wobble demo (conflicts with steady-melody preference).",
 "UBM1voFCHRs":"Sponsored podcast-style drum-layering talk; role list (sub/body/transient/noise/ambience) plus generic mixing tips, partly overlapping the missing-piece layering skill from UCIIQJSGw3w. Advice-heavy with sponsorship bookends.",
 "BkzNlz7Uuv8":"Held: conversational walkthrough with few explicit parameter values; revisit only if bass gap remains."
}
for v,reason in rej.items():
    if v=="BkzNlz7Uuv8": continue
    os.makedirs(f"{R}/distilled/{v}",exist_ok=True)
    open(f"{R}/distilled/{v}/REJECTED.md","w").write(f"# Rejected: {v}\n\nReason: {reason}\n")
print("rejections written")
