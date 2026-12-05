# Pluto

A Jupiter-8-style polyphonic synthesizer for Akai MPC standalone (MPC OS 3.10.1+, External Plugin Support), by BIG1990. Not an emulation of any specific instrument; the name and sound are original.

## Sound engine
Version 3 runs on the voice engine of the Ju-08 plugin by Stephane Schmitz (itself the float engine of jupiter8_esp32; MIT licence, see `LICENSE-ju08`): analog-style drifting oscillators with polyBLEP, an OTA-style ladder filter that saturates like the original, and the Jupiter's envelope and LFO behaviour. Pluto keeps its own 58 parameters, front panel, chorus, phaser and bus limiter.
- 8 voices; modes: **Poly** (8x1), **Dual** (4x2 stacked), **Unison** (1x8), **Solo** (mono, last-note priority, portamento, legato).
- 2 oscillators per voice (Tri / Saw / Pulse / Square, 32'-2'), PWM, hard **Sync**, **Cross Mod**, Osc2 fine tune (+-50 ct, as on the Jupiter; 32' plays as 16'), noise, Env>Pitch (both oscillators or Osc2 only).
- HPF plus resonant low-pass filter (12 or 24 dB), key follow, velocity, filter envelope and amp ADSR.
- LFO (Tri/Saw/Square/Random) with onset delay, routed to pitch, PWM, filter and amp; mod wheel to pitch/filter; pitch bend range.
- Effects (EQ, Phaser, Chorus, Delay), all off by default except where a preset turns them on.

## Pages (MPC function keys)
OSC, FILTER (filter + both envelopes), PLAY (mode, voices, LFO, wheel), EQ, MOD FX (chorus + phaser), DELAY.

## Presets (128, 13 banks)
Select with MIDI Program Change (0-127), or CC 3 (value 0-127) as a fallback. Names are descriptive of the classic sounds this style is known for.
Glide is a 0-10 knob (4 is about 0.2 s); no preset goes above 4. Solo patches use last-note priority.
- **Lead Soft** (0-10, 11): Soft Sync Lead, Flute Lead, Mellow Lead, Vox Humana, Warm Solo, Pulse Solo, Cello Lead, Violin Solo, Oboe Lead, Whistle, Breath Lead
- **Lead Bright** (11-22, 12): Sync Sweep Lead, Jupiter Lead, Screaming Sync, Cross Mod Lead, Pop Lead, Fat Unison, Octave Lead, Hard Pulse, Zap Lead, Square Lead, Sci-Fi Lead, Unison Stack
- **Bass** (23-34, 12): Jupiter Bass, Sync Bass, Fat Bass, Pulse Bass, Sub Bass, Pluck Bass, Funk Bass, Sequencer Bass, Acid-ish Bass, Rubber Bass, Dual Bass, Poly Bass
- **Pad** (35-46, 12): Warm Pad, Sweep Pad, Jupiter Strings, Slow Strings, Choir Pad, Glass Pad, Space Pad, Dark Pad, Evolving Pad, Air Pad, Sync Pad, Dual Pad
- **Synth** (47-58, 12): Poly Synth, Saw Stack, Sync Poly, Pulse Poly, Square Poly, Hollow Synth, Cross Mod Poly, Space Whistle, Ensemble, Unison Synth, Soft Poly, 80s Stab
- **Keys** (59-70, 12): Tremolo Keys, Pluck Keys, Clav, Organ, Marimba, Vibraphone, E-Piano, Harpsichord, Glass Keys, Bell Keys, Soft Keys, Mallet Keys
- **Motion** (71-81, 11): Sample & Hold, Auto Sweeper, Pulse Motion, Rise FX, Noise Wind, Sync Sweep, Phase Motion, Trem Pad, Random Arp Pad, Slow Wash, Arp Pluck
- **Brass** (82-93, 12): Jupiter Brass, Bright Brass, Soft Brass, Brass Section, Brass Stab, Fanfare, Mellow Horn, Slow Swell Brass, Synth Brass 2, Dark Brass, Unison Brass, Pulse Brass
- **Pluck** (94-104, 11): Arp Pluck 2, Synth Pluck, Pizzicato, Harp, Kalimba, Muted Pluck, Stab Pluck, Pulse Pluck, Wood Pluck, Delay Pluck, Sync Pluck
- **Ju Pad** (105-111, 7): Jupiter Pad, PWM Pad, Warm Pad, Slow Sweep, Glass Pad, Dark Pad, Air Pad
- **Ju Strings** (112-117, 6): Strings, Ensemble, Slow String, Bright Str, 80S Strings, High String
- **Ju Brass** (118-122, 5): Brass Sect, Soft Brass, Poly Brass, Swell Brass, Sync Brass
- **Ju Keys** (123-127, 5): E-Piano, Clav, Organ, Soft Keys, Poly Pluck

The Ju banks are the Ju-08 plugin's factory sounds (original sounds made for that plugin), converted to Pluto's controls and calibrated for level. They are written for the chorus: turn on **Chorus** (MOD FX page) as the presets do, and add reverb with a reverb plugin after Pluto.

## Install
Copy the `BIG1990 - VST - Pluto` folder into a folder named `VST2 Plugins` on your MPC drive (see INSTALL.txt in the zip).

## Notes
Tested in a scripted host on a computer (sound, polyphony, sync, filter slopes, LFO, all 128 presets finite and unclipped). Not yet tested on MPC hardware: CPU load on 32-bit models, and whether the preset name label refreshes after a MIDI-driven change.

## Credits
Voice engine: Ju-08 / jupiter8_esp32 by Stephane Schmitz (eldontyrellcorp), MIT. Pluto's changes to it: note velocity, Dual/Unison detune and solo legato. Everything else, BIG1990.
