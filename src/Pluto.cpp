// Pluto.cpp - an 8-voice Jupiter-8-style polysynth for the MPC, by BIG1990.
//
// SPDX-License-Identifier: MIT
//
// The voices are the float engine of jupiter8_esp32 / the Ju-08 plugin by Stephane Schmitz (MIT, see
// LICENSE-ju08 and the j8 files in this folder): two VCOs with sync and cross mod, HPF, 12/24 dB OTA-style
// low-pass, ENV-1 / ENV-2, LFO, analog tolerance and drift. This file is the bridge: Pluto's 58 parameters
// (plain units: Hz, ms, %, semitones) are converted to the engine's panel values once per block, MIDI goes
// to the engine's event queue, and the output passes through Pluto's own phaser, chorus and bus limiter.
//
//   Mode:  Poly = 8 voices (Poly-1)   Dual = 4 notes x 2 detuned layers (Dual key mode)
//          Unison = every voice on the played key, detuned   Solo = one voice, last-note priority
//
// Everything on the audio thread is allocation free.

#include <cstring>
#include <cmath>
#include <new>
#include "mpc_plugin.h"
#include "dsp/math.h"
#include "dsp/smoother.h"
#include "big_modfx.h"
#include "engine.h"

using namespace mpc::dsp;

namespace {

constexpr int kPresetCC = 3;      // CC 3 = select program 0..N (fallback for Program Change)

// Glide knob is 0..10; time grows roughly with the square of the knob (4 is about 0.2 s, 10 about 1.5 s).
static inline float glideKnobToMs(float g) { return g <= 0.0f ? 0.0f : 1500.0f * std::pow(g * 0.1f, 2.2f); }

// The engine's value mappings all rise with the byte, so a plain value maps back by bisection.
template <class F> static uint8_t inv(F f, float target)
{
    int lo = 0, hi = 255;
    while (lo < hi) { const int m = (lo + hi) / 2; if (f((uint8_t)m) < target) lo = m + 1; else hi = m; }
    if (lo > 0 && std::fabs(f((uint8_t)(lo - 1)) - target) < std::fabs(f((uint8_t)lo) - target)) --lo;
    return (uint8_t)lo;
}
static inline uint8_t byteOf(float x01) { return (uint8_t)clamp((int)std::lround(x01 * 255.0f), 0, 255); }

} // namespace

class Pluto : public mpc::Plugin
{
public:
    // [P] Parameter order is permanent (host automation uses the index).
    enum Params
    {
        kVolume, kMode, kPorta, kLegato, kDetune, kSpread, kBendRange,
        kO1Range, kO1Wave, kO1PW, kO2Range, kO2Wave, kO2PW, kO2Tune, kSync, kXMod,
        kO1Level, kO2Level, kNoise, kEnvPitch, kEnvDest,
        kHpf, kCutoff, kReso, kSlope, kEnvAmt, kKeyFollow, kVelSens,
        kFAttack, kFDecay, kFSustain, kFRelease, kAAttack, kADecay, kASustain, kARelease,
        kLfoShape, kLfoRate, kLfoDelay, kLfoPitch, kLfoPW, kLfoFilter, kLfoAmp, kWheelPitch, kWheelFilter,
        kPhOn, kPhRate, kPhDepth, kPhCenter, kPhFeedback, kPhStages, kPhMix,
        kChOn, kChSpeed, kChDepth, kChSpread, kChIntensity, kChMix,
        kNumParams
    };

    static mpc::PluginInfo makeInfo()
    {
        mpc::PluginInfo i;
        i.name = "Pluto";
        i.vendor = "BIG1990";
        i.uniqueId = MPC_FOURCC('B', 'h', 'W', 'B');   // must match "uid" in plugin.json
        i.version = 3000;
        i.isInstrument = true;
        i.numInputs = 0;
        i.numOutputs = 2;
        return i;
    }

    Pluto() : mpc::Plugin(makeInfo())
    {
        using namespace mpc;
        const std::vector<std::string> ranges = {"32'", "16'", "8'", "4'", "2'"};
        const std::vector<std::string> waves = {"Tri", "Saw", "Pulse", "Square"};

        addParam(floatParam ("vol",     "Volume",       -40.0f, 24.0f, -3.0f, "dB", 1));    // param 0: master volume
        addParam(choiceParam("mode",    "Mode",         {"Poly", "Dual", "Unison", "Solo"}, 0));
        addParam(floatParam ("porta",   "Portamento",   0.0f, 10.0f, 0.0f, "", 1));
        addParam(boolParam  ("legato",  "Legato",       true));
        addParam(floatParam ("detune",  "Detune",       0.0f, 50.0f, 12.0f, "ct", 0));
        addParam(floatParam ("spread",  "Stereo Spread",0.0f, 100.0f, 60.0f, "%", 0));
        addParam(intParam   ("bend",    "Bend Range",   0, 12, 2, "st"));
        // oscillators
        addParam(choiceParam("o1range", "Osc1 Range",   ranges, 2));
        addParam(choiceParam("o1wave",  "Osc1 Wave",    waves, 1));
        addParam(floatParam ("o1pw",    "Osc1 PW",      5.0f, 95.0f, 50.0f, "%", 0));
        addParam(choiceParam("o2range", "Osc2 Range",   ranges, 2));
        addParam(choiceParam("o2wave",  "Osc2 Wave",    waves, 1));
        addParam(floatParam ("o2pw",    "Osc2 PW",      5.0f, 95.0f, 50.0f, "%", 0));
        addParam(floatParam ("o2tune",  "Osc2 Tune",    -50.0f, 50.0f, 0.0f, "ct", 0));
        addParam(boolParam  ("sync",    "Sync",         false));
        addParam(floatParam ("xmod",    "Cross Mod",    0.0f, 100.0f, 0.0f, "%", 0, 0.6f));
        addParam(floatParam ("o1lvl",   "Osc1 Level",   0.0f, 100.0f, 100.0f, "%", 0));
        addParam(floatParam ("o2lvl",   "Osc2 Level",   0.0f, 100.0f, 80.0f, "%", 0));
        addParam(floatParam ("noise",   "Noise",        0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("envpit",  "Env>Pitch",    -12.0f, 12.0f, 0.0f, "st", 1));
        addParam(choiceParam("envdst", "Env Dest",      {"Both", "Osc2"}, 0));
        // filter
        addParam(logParam   ("hpf",     "HPF",          20.0f, 2000.0f, 20.0f, "Hz", 0));
        addParam(logParam   ("cutoff",  "Cutoff",       20.0f, 18000.0f, 3000.0f, "Hz", 0));
        addParam(floatParam ("reso",    "Resonance",    0.0f, 100.0f, 20.0f, "%", 0));
        addParam(choiceParam("slope",   "Slope",        {"12 dB", "24 dB"}, 1));
        addParam(floatParam ("envamt",  "Env Amount",   -100.0f, 100.0f, 40.0f, "%", 0));
        addParam(floatParam ("keyfol",  "Key Follow",   0.0f, 150.0f, 50.0f, "%", 0));
        addParam(floatParam ("velsens", "Velocity",     0.0f, 100.0f, 40.0f, "%", 0));
        // envelopes
        addParam(logParam   ("fatk",    "Filt Attack",  1.0f, 5000.0f, 5.0f, "ms", 0));
        addParam(logParam   ("fdec",    "Filt Decay",   1.0f, 5000.0f, 400.0f, "ms", 0));
        addParam(floatParam ("fsus",    "Filt Sustain", 0.0f, 100.0f, 30.0f, "%", 0));
        addParam(logParam   ("frel",    "Filt Release", 1.0f, 5000.0f, 300.0f, "ms", 0));
        addParam(logParam   ("aatk",    "Amp Attack",   1.0f, 5000.0f, 3.0f, "ms", 0));
        addParam(logParam   ("adec",    "Amp Decay",    1.0f, 5000.0f, 300.0f, "ms", 0));
        addParam(floatParam ("asus",    "Amp Sustain",  0.0f, 100.0f, 80.0f, "%", 0));
        addParam(logParam   ("arel",    "Amp Release",  1.0f, 5000.0f, 250.0f, "ms", 0));
        // LFO
        addParam(choiceParam("lfoshp",  "LFO Shape",    {"Tri", "Saw", "Square", "Random"}, 0));
        addParam(logParam   ("lforate", "LFO Rate",     0.1f, 30.0f, 5.0f, "Hz", 2));
        addParam(floatParam ("lfodly",  "LFO Delay",    0.0f, 3000.0f, 0.0f, "ms", 0, 0.5f));
        addParam(floatParam ("lfopit",  "LFO>Pitch",    0.0f, 12.0f, 0.0f, "st", 2, 0.5f));
        addParam(floatParam ("lfopw",   "LFO>PWM",      0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("lfoflt",  "LFO>Filter",   0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("lfoamp",  "LFO>Amp",      0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("whlpit",  "Wheel>Pitch",  0.0f, 12.0f, 0.5f, "st", 2, 0.5f));
        addParam(floatParam ("whlflt",  "Wheel>Filter", 0.0f, 100.0f, 0.0f, "%", 0));
        // effects (names shared with Sprocket)

        addParam(boolParam ("phon",   "Phaser On",      false));
        addParam(logParam  ("phrate", "Phaser Rate",    0.05f, 5.0f, 0.5f, "Hz", 2));
        addParam(floatParam("phdep",  "Phaser Depth",   0.0f, 100.0f, 70.0f, "%", 0));
        addParam(logParam  ("phctr",  "Phaser Center",  100.0f, 5000.0f, 800.0f, "Hz", 0));
        addParam(floatParam("phfb",   "Phaser Feedback",-90.0f, 90.0f, 40.0f, "%", 0));
        addParam(choiceParam("phstg", "Phaser Stages",  {"2", "4", "6", "8", "12"}, 1));
        addParam(floatParam("phmix",  "Phaser Mix",     0.0f, 100.0f, 50.0f, "%", 0));
        addParam(boolParam ("chon",   "Chorus On",      false));
        addParam(logParam  ("chspd",  "Chorus Speed",   0.1f, 1.0f, 0.4f, "Hz", 2));
        addParam(floatParam("chdep",  "Chorus Depth",   0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam("chspr",  "Chorus Spread",  0.0f, 100.0f, 60.0f, "%", 0));
        addParam(floatParam("chint",  "Chorus Intensity", 0.0f, 100.0f, 35.0f, "%", 0));
        addParam(floatParam("chmix",  "Chorus Mix",     0.0f, 100.0f, 50.0f, "%", 0));

        if (numParams() != kNumParams) mpc::log("Pluto: parameter count mismatch (%d vs %d)", numParams(), (int)kNumParams);

        auto program = [this](const char* name, std::initializer_list<std::pair<int, float>> overrides)
        {
            std::vector<float> v((size_t)numParams());
            for (int i = 0; i < numParams(); ++i) v[(size_t)i] = param(i).def;
            for (const auto& o : overrides) v[(size_t)o.first] = o.second;
            addProgram(name, std::move(v));
        };
#include "presets.inc"
    }

    // ----- lifecycle --------------------------------------------------------
    void prepare(double sampleRate, int /*maxBlockSize*/) override
    {
        sr_ = (float)sampleRate;
        fx_.prepare(sampleRate);
        lim_.prepare(sampleRate, 0.6f);
        engine_.~Engine();
        new (&engine_) j8::Engine();
        engine_.init((float)sampleRate);
        volume_.setTime(10.0f, sampleRate);
        volume_.snap(dbToGain(get(kVolume)));
        avail_ = 0;
        syncParams();
    }

    void reset() override
    {
        fx_.reset();
        lim_.reset();
        engine_.pushEvent(j8::Event{j8::Event::AllOff, 0, 0, j8::kAnyChannel});
        volume_.snap(dbToGain(get(kVolume)));
        avail_ = 0;
    }

    // ----- audio ------------------------------------------------------------
    void process(mpc::ProcessContext& ctx) override
    {
        ctx_ = &ctx;
        float* L = ctx.outputs[0];
        float* R = ctx.numOutputs > 1 ? ctx.outputs[1] : ctx.outputs[0];
        const int n = ctx.numFrames;
        syncParams();
        volume_.setTarget(dbToGain(get(kVolume)));

        int ev = 0, pos = 0;
        while (pos < n)
        {
            if (avail_ == 0)
            {
                while (ev < ctx.numMidiEvents && ctx.midi[ev].sampleOffset <= pos) handleMidi(ctx.midi[ev++]);
                renderBlock();
            }
            const int take = avail_ < n - pos ? avail_ : n - pos;
            const int rd = j8::kBlock - avail_;
            std::memcpy(L + pos, bufL_ + rd, sizeof(float) * (size_t)take);
            if (R != L) std::memcpy(R + pos, bufR_ + rd, sizeof(float) * (size_t)take);
            avail_ -= take;
            pos += take;
        }
        while (ev < ctx.numMidiEvents) handleMidi(ctx.midi[ev++]);

        for (int i = 0; i < n; ++i)
        {
            const float g = volume_.process() * outGain_;
            float l = L[i] * g, r = (R != L) ? R[i] * g : l;
            lim_.process(l, r);
            L[i] = softClip(l);
            if (R != L) R[i] = softClip(r);
        }
        if (R != L) fx_.process(L, R, n, readFx());
    }

private:
    big::ModFx fx_;
    big::BusLimiter lim_;
    big::ModFxParams readFx() const
    {
        big::ModFxParams p;
        static const int stg[5] = {2, 4, 6, 8, 12};
        p.phOn = getBool(kPhOn); p.phRate = get(kPhRate); p.phDepth = get(kPhDepth) * 0.01f; p.phCenter = get(kPhCenter);
        p.phFb = get(kPhFeedback) * 0.01f; p.phStages = stg[clamp(getInt(kPhStages), 0, 4)]; p.phMix = get(kPhMix) * 0.01f;
        p.chOn = getBool(kChOn); p.chSpeed = get(kChSpeed); p.chDepth = get(kChDepth) * 0.01f; p.chSpread = get(kChSpread) * 0.01f;
        p.chInt = get(kChIntensity) * 0.01f; p.chMix = get(kChMix) * 0.01f;
        return p;
    }

    // ----- Pluto parameters -> engine panel values ----------------------------
    void syncParams()
    {
        using namespace j8;
        const int mode = getInt(kMode);
        Patch& pt = engine_.patch[0];
        uint8_t* v = pt.v;
        uint8_t* g = engine_.global;

        // voices
        v[P_ASSIGN] = (uint8_t)(mode == 0 || mode == 1 ? AS_POLY1 : (mode == 2 ? AS_UNISON : AS_SOLO));
        g[G_KEYMODE] = (uint8_t)(mode == 1 ? KM_DUAL : KM_WHOLE);
        g[G_CH_U] = 0; g[G_CH_L] = 0;
        g[G_ARP_ON] = 0; g[G_HOLD_U] = 0; g[G_HOLD_L] = 0;
        g[G_BAL_U] = 255; g[G_BAL_L] = 255;
        g[G_VOLUME] = 200;
        engine_.detuneCents = (mode == 1 || mode == 2) ? get(kDetune) : 0.0f;
        engine_.velSens = get(kVelSens) * 0.01f;
        engine_.legato = getBool(kLegato);
        engine_.stereoLayers = mode == 1;
        const float portaMs = mode == 3 ? glideKnobToMs(get(kPorta)) : 0.0f;
        g[G_PORTA_MODE] = portaMs > 0.0f ? PM_ON : PM_OFF;
        g[G_PORTA_TIME] = portaMs > 0.0f ? inv(mapPortaTime, portaMs * 0.001f) : 0;
        g[G_BEND_VCO] = byteOf(get(kBendRange) / 12.0f); g[G_BEND_V1] = 1; g[G_BEND_V2] = 1;
        g[G_BEND_VCF] = 0; g[G_BEND_VCFSW] = 0;
        g[G_MOD_VCO] = byteOf(get(kWheelPitch) / 6.0f); g[G_MOD_VCOSW] = 1;
        g[G_MOD_VCF] = byteOf(get(kWheelFilter) * 0.01f * 3.0f / 2.0f); g[G_MOD_VCFSW] = 1;
        g[G_MOD_RISE] = 0;
        g[G_VINTAGE] = 128;

        // oscillators
        const int w1 = getInt(kO1Wave), w2 = getInt(kO2Wave);
        v[P_V1_RANGE] = (uint8_t)clamp(getInt(kO1Range) - 1, 0, 3);
        v[P_V2_RANGE] = (uint8_t)clamp(getInt(kO2Range) - 1, 0, 3);
        v[P_V1_WAVE] = (uint8_t)w1;
        v[P_V2_LOW] = 0;
        v[P_V2_SYNC] = getBool(kSync) ? 1 : 0;
        v[P_V2_TUNE] = (uint8_t)clamp((int)std::lround(128.0f + clamp(get(kO2Tune), -50.0f, 50.0f) * (127.0f / 50.0f)), 0, 255);
        const float xm = get(kXMod) * 0.01f;
        v[P_V1_XMOD] = xm > 0.0f ? inv(mapXmodOct, std::log2(1.0f + 1.5f * xm)) : 0;
        float l1 = get(kO1Level) * 0.01f, l2 = get(kO2Level) * 0.01f;
        const float nz = get(kNoise) * 0.01f;
        if (nz > 0.04f && l2 <= nz) { v[P_V2_WAVE] = V2_NOISE; l2 = nz; }
        else v[P_V2_WAVE] = (uint8_t)(w2 == 0 ? V2_SINE : (w2 == 1 ? V2_SAW : V2_PULSE));
        const float sum = l1 + l2;
        v[P_MIX] = sum > 0.0001f ? byteOf(l2 / sum) : 0;
        mixGain_ = sum;

        // pitch modulation
        const float envSt = get(kEnvPitch);
        v[P_VM_ENV] = inv(mapVcoEnvOct, std::fabs(envSt) / 12.0f);
        v[P_VM_LFO] = inv(mapVcoLfoOct, get(kLfoPitch) / 12.0f);
        v[P_VM_DEST] = (uint8_t)(getInt(kEnvDest) == 1 ? DEST_VCO2 : DEST_BOTH);

        // pulse width: manual, or swept by the LFO
        const float lfoPw = get(kLfoPW) * 0.01f;
        float pw = (w1 == 2 ? get(kO1PW) : get(kO2PW)) * 0.01f;
        if (pw > 0.5f) pw = 1.0f - pw;
        if (lfoPw > 0.0f) { v[P_VM_PWMODE] = PW_LFO; v[P_VM_PW] = byteOf(2.0f * lfoPw); }
        else { v[P_VM_PWMODE] = PW_MAN; v[P_VM_PW] = byteOf((0.5f - pw) / 0.45f); }

        // filter
        v[P_HPF] = get(kHpf) <= 25.0f ? 0 : inv(mapHpf, get(kHpf));
        v[P_VCF_CUT] = inv(mapCutoff, get(kCutoff));
        v[P_VCF_RES] = byteOf(get(kReso) * 0.01f);
        v[P_VCF_SLOPE] = (uint8_t)(getInt(kSlope) == 1 ? 1 : 0);
        const float envAmt = get(kEnvAmt) * 0.01f;
        v[P_VCF_ENV] = byteOf(std::fabs(envAmt) * 6.0f / 9.0f);
        v[P_VCF_ENVSEL] = 0;
        v[P_VCF_LFO] = inv(mapVcfLfoOct, get(kLfoFilter) * 0.01f * 3.0f);
        v[P_VCF_KEY] = byteOf(get(kKeyFollow) / 120.0f);
        v[P_E1_POL] = (envAmt < 0.0f || envSt < 0.0f) ? 1 : 0;
        v[P_VCA_LEVEL] = 255;
        v[P_VCA_LFO] = (uint8_t)clamp((int)std::lround(get(kLfoAmp) * 0.03f), 0, 3);

        // envelopes: ENV-1 = filter (and pitch), ENV-2 = amplifier. Pluto's decay/release ms is the time to fall 80 dB,
        // the engine's is the time to fall 40 dB: half the number.
        v[P_E1_A] = inv(mapAttack, get(kFAttack) * 0.001f); v[P_E1_D] = inv(mapDecay, get(kFDecay) * 0.0005f);
        v[P_E1_S] = byteOf(get(kFSustain) * 0.01f);         v[P_E1_R] = inv(mapDecay, get(kFRelease) * 0.0005f);
        v[P_E2_A] = inv(mapAttack, get(kAAttack) * 0.001f); v[P_E2_D] = inv(mapDecay, get(kADecay) * 0.0005f);
        v[P_E2_S] = byteOf(get(kASustain) * 0.01f);         v[P_E2_R] = inv(mapDecay, get(kARelease) * 0.0005f);
        v[P_E1_KEY] = 0; v[P_E2_KEY] = 0;

        // LFO
        v[P_LFO_WAVE] = (uint8_t)clamp(getInt(kLfoShape), 0, 3);
        v[P_LFO_RATE] = inv(mapLfoRate, get(kLfoRate));
        v[P_LFO_DELAY] = byteOf(std::sqrt(clamp(get(kLfoDelay) * 0.001f / 4.0f, 0.0f, 1.0f)));

        if (mode == 1) std::memcpy(engine_.patch[1].v, v, P_COUNT);   // Dual: both layers play the same sound

        // level: the engine's mixer is a crossfade, Pluto's two oscillator levels add
        static const float kModeGain[4] = {1.0f, 0.72f, 0.40f, 1.0f};
        outGain_ = kModeGain[clamp(mode, 0, 3)] * (mixGain_ > 0.0001f ? 0.5f * mixGain_ : 0.0f) * kCal;
    }

    void renderBlock()
    {
        float up[j8::kBlock], lo[j8::kBlock];
        std::memset(up, 0, sizeof(up));
        std::memset(lo, 0, sizeof(lo));
        engine_.prepareBlock();
        engine_.render(0, j8::kNumVoices, up, lo);
        engine_.finish(up, lo, bufL_, bufR_);
        avail_ = j8::kBlock;
    }

    // ----- MIDI -------------------------------------------------------------
    void handleMidi(const mpc::MidiEvent& ev)
    {
        const uint8_t ch = j8::kAnyChannel;
        if (ev.isNoteOn()) engine_.pushEvent(j8::Event{j8::Event::NoteOn, (uint8_t)ev.note(), (int16_t)ev.velocity(), ch});
        else if (ev.isNoteOff()) engine_.pushEvent(j8::Event{j8::Event::NoteOff, (uint8_t)ev.note(), 0, ch});
        else if (ev.isProgramChange()) selectProgram(ev.data[1]);
        else if (ev.isAllNotesOff()) engine_.pushEvent(j8::Event{j8::Event::AllOff, 0, 0, ch});
        else if (ev.isController())
        {
            const int cc = ev.controller(), val = ev.controllerValue();
            if (cc == kPresetCC) selectProgram(val);
            else if (cc == 1) engine_.pushEvent(j8::Event{j8::Event::Mod, (uint8_t)val, 0, ch});
            else if (cc == 64) engine_.pushEvent(j8::Event{j8::Event::Sustain, (uint8_t)val, 0, ch});
            else if (cc == 120 || cc == 123) engine_.pushEvent(j8::Event{j8::Event::AllOff, 0, 0, ch});
        }
        else if (ev.isPitchBend()) engine_.pushEvent(j8::Event{j8::Event::Bend, 0, (int16_t)ev.pitchBend(), ch});
    }

    // Apply a built-in program from the audio thread (Plugin::setProgram would also schedule a reset()).
    void selectProgram(int index)
    {
        if (index < 0 || index >= (int)programs_.size()) return;
        currentProgram_ = index;
        const mpc::Program& p = programs_[(size_t)index];
        for (int k = 0; k < numParams() && k < (int)p.plainValues.size(); ++k) set(k, p.plainValues[(size_t)k]);
        syncParams();
    }

    static constexpr float kCal = 2.0f;     // overall level trim, set from offline measurements

    j8::Engine engine_;
    float bufL_[j8::kBlock] = {0}, bufR_[j8::kBlock] = {0};
    int avail_ = 0;
    float sr_ = 44100.0f;
    float mixGain_ = 1.0f, outGain_ = 1.0f;
    Smoother volume_;
    mpc::ProcessContext* ctx_ = nullptr;
};

MPC_PLUGIN_ENTRY(Pluto)
