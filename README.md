<p align="center"><img src="branding/big1990-logo.png" alt="BIG1990" width="220"></p>

# Pluto

A Jupiter-8-style polyphonic synthesizer for Akai MPC standalone (MPC OS 3.10.1+, External Plugin Support), by BIG1990. Not an emulation of any specific instrument; the name and sound are original.


## Screens (approximate previews)
These are mock-ups rendered from the real skin graphics with sample values; the plugin runs on the MPC touchscreen (1280x628).

**FILTER**

![Pluto FILTER](docs/previews/pluto-filter.jpg)

**OSC**

![Pluto OSC](docs/previews/pluto-osc.jpg)

**PLAY**

![Pluto PLAY](docs/previews/pluto-play.jpg)

**MOD FX**

![Pluto MOD FX](docs/previews/pluto-mod-fx.jpg)


## Sound engine
- 8 voices; modes: **Poly** (8x1), **Dual** (4x2 stacked), **Unison** (1x8), **Solo** (mono, last-note priority, portamento, legato).
- 2 oscillators per voice (Tri / Saw / Pulse / Square, 32'-2'), PWM, hard **Sync**, **Cross Mod**, Osc2 fine tune (+-1200 ct), noise, Env>Pitch (both oscillators or Osc2 only).
- HPF plus resonant low-pass filter (12 or 24 dB), key follow, velocity, filter envelope and amp ADSR.
- LFO (Tri/Saw/Square/Random) with onset delay, routed to pitch, PWM, filter and amp; mod wheel to pitch/filter; pitch bend range.

## Pages (MPC function keys)
OSC, FILTER (filter + both envelopes), PLAY (mode, voices, LFO, wheel), MOD FX (chorus, phaser).

## Presets (105, 9 banks)
Select with MIDI Program Change (0-104), or CC 3 (value 0-104) as a fallback. Names are descriptive of the classic sounds this style is known for.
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

## 2.1.1 - "PLUTO" name badge on the front panel (sound unchanged)

## 2.1.0 - Chorus and Phaser back, cleaner chords, Jupiter look

- New **MOD FX** page: Chorus and Phaser are back. Both default to off, and the programs that used them have them switched on again. EQ and Delay stay removed for the future multi-effects plugin. The new controls are added at the end of the parameter list, so 2.0.0 automation keeps working.
- **Chords no longer get hot or crispy.** Eight voices with the filter open used to sum far past clipping and slam the output soft clipper. A smooth bus limiter now sits ahead of it, and all 105 programs are re-levelled.
- Volume now goes up to +24 dB (was +6 dB).
- New front panel in the style of a Roland Jupiter-8: charcoal panel, wood end cheeks, white legends with coloured section rules, black knobs with a white pointer, slim slider caps and red LED buttons.

## 2.0.0 - engine update, effects removed

- Effects (EQ, Phaser, Chorus, Delay) removed; they will return as a separate multi-effects plugin. Parameter numbering changed, so projects saved with 1.x need their automation re-assigned.
- No other sound changes: the synth engine is as in 1.3.0. Presets that used effects now sound dry, so their levels may differ slightly.

## 1.3.0 - new front panel

Redesigned screens: flat violet-black cards with thin neon arc knobs and mint accents. Same sound and parameters as the previous version.

## Install
Copy the `BIG1990 - VST - Pluto` folder into a folder named `VST2 Plugins` on your MPC drive (see INSTALL.txt in the zip).

## Notes
Tested in a scripted host on a computer (sound, polyphony, sync, filter slopes, LFO, all 105 presets finite and unclipped). Not yet tested on MPC hardware: CPU load on 32-bit models, and whether the preset name label refreshes after a MIDI-driven change.

## Building
This folder is a plugin project for the [MPC Plugin Builder SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk). Copy it to `plugins/Pluto` inside a checkout of the SDK, then:

    python3 tools/build.py plugins/Pluto
    python3 tools/validate.py plugins/Pluto
    python3 tools/package.py plugins/Pluto

- `releases/` holds the last packaged build (see the release zips).
- `presets/` has the preset specs and generator scripts. `gen_presets.py` writes `src/presets.inc`. The measure/sweep scripts in `presets/tests/` normalise and check preset loudness with a scripted host (paths inside are for the original workspace).
- `tools/art2/` and `tools/gen/` generate the skins and page backgrounds. The logo is in `branding/` and the fonts are in `tools/fonts/`; some scripts still point at absolute paths from the original workspace, so adjust those if you re-run them.
