// fx_chain.h - BIG1990 master effects: EQ -> Phaser -> Chorus -> Delay, stereo in / stereo out.
//
// SPDX-License-Identifier: MIT
//
// Plain DSP (no plugin base class): the plugin fills an FxParams once per block and calls process().
// Allocation happens only in prepare(). Everything else is realtime safe.

#ifndef BIG1990_FX_CHAIN_H
#define BIG1990_FX_CHAIN_H

#include <cmath>
#include <cstring>
#include "dsp/math.h"
#include "dsp/biquad.h"
#include "dsp/delay_line.h"
#include "dsp/tempo.h"

namespace big {

struct FxParams
{
    bool  eqOn = false;
    float eqLowF = 200, eqLowG = 0, eqMidF = 1000, eqMidQ = 1, eqMidG = 0, eqHighF = 6000, eqHighG = 0, eqOut = 0;
    bool  phOn = false;
    float phRate = 0.5f, phDepth = 0.7f, phCenter = 800, phFb = 0.4f; int phStages = 4; float phMix = 0.5f;
    bool  chOn = false;
    float chSpeed = 0.4f, chDepth = 0.5f, chSpread = 0.6f, chInt = 0.35f, chMix = 0.5f;
    bool  dlOn = false, dlSync = false;
    float dlTimeMs = 350; int dlDiv = 7; float dlRatio = 0, dlHpf = 100, dlWidth = 0.5f, dlFb = 0.35f,
          dlDamp = 8000, dlReso = 0, dlResoF = 1000, dlMix = 0.3f;
};

class FxChain
{
public:
    void prepare(double sr)
    {
        sr_ = (float)sr;
        const int maxDelay = (int)(2.05 * sr) + 8;
        dlL_.prepare(maxDelay); dlR_.prepare(maxDelay);
        chL_.prepare((int)(0.040 * sr) + 8); chR_.prepare((int)(0.040 * sr) + 8);
        eqKey_[0] = -1.0f; resoKey_ = -1.0f;
        reset();
    }

    void reset()
    {
        for (int c = 0; c < 2; ++c) { eqLo_[c].reset(); eqMid_[c].reset(); eqHi_[c].reset(); resoBq_[c].reset(); }
        dlL_.reset(); dlR_.reset(); chL_.reset(); chR_.reset();
        hpS_[0] = hpS_[1] = lpS_[0] = lpS_[1] = 0.0f;
        chPh_ = 0.0f; chPh2_ = 0.25f; dlT_ = -1.0f;
        std::memset(phZ_, 0, sizeof(phZ_)); phFbS_[0] = phFbS_[1] = 0.0f; phPh_ = 0.0f; phCnt_ = 0;
        eqWas_ = phWas_ = chWas_ = dlWas_ = false;
    }

    void process(float* L, float* R, int n, double bpm, const FxParams& p)
    {
        using namespace mpc::dsp;
        const bool eqOn = p.eqOn, phOn = p.phOn, chOn = p.chOn, dlOn = p.dlOn;
        if (!eqOn && !phOn && !chOn && !dlOn) { eqWas_ = phWas_ = chWas_ = dlWas_ = false; return; }

        if (eqOn)
        {
            const float key[7] = {p.eqLowF, p.eqLowG, p.eqMidF, p.eqMidQ, p.eqMidG, p.eqHighF, p.eqHighG};
            if (std::memcmp(key, eqKey_, sizeof(key)) != 0)
            {
                std::memcpy(eqKey_, key, sizeof(key));
                const BiquadCoeffs lo = BiquadCoeffs::lowShelf(sr_, key[0], 0.7071f, key[1]);
                const BiquadCoeffs mid = BiquadCoeffs::peak(sr_, key[2], key[3], key[4]);
                const BiquadCoeffs hi = BiquadCoeffs::highShelf(sr_, key[5], 0.7071f, key[6]);
                for (int c = 0; c < 2; ++c) { eqLo_[c].setCoeffs(lo); eqMid_[c].setCoeffs(mid); eqHi_[c].setCoeffs(hi); }
            }
            eqOutT_ = dbToGain(p.eqOut);
            if (!eqWas_) { for (int c = 0; c < 2; ++c) { eqLo_[c].reset(); eqMid_[c].reset(); eqHi_[c].reset(); } eqOut_ = eqOutT_; }
        }
        eqWas_ = eqOn;

        static const int kStageCounts[5] = {2, 4, 6, 8, 12};
        const int phStages = clamp(p.phStages, 2, 12);
        const float phInc = p.phRate / sr_, phMixT = p.phMix;
        (void)kStageCounts;
        if (phOn && !phWas_) { std::memset(phZ_, 0, sizeof(phZ_)); phFbS_[0] = phFbS_[1] = 0.0f; phMix_ = phMixT; phCnt_ = 0; }
        phWas_ = phOn;

        const float chInc = p.chSpeed / sr_, chSpread = p.chSpread * 0.5f;
        const float chBase = 0.012f * sr_, chExc = p.chDepth * 0.007f * sr_;
        if (chOn && !chWas_) { chL_.reset(); chR_.reset(); chMix_ = p.chMix; }
        chWas_ = chOn;

        float dlTarget = 0.0f, shortL = 0.0f, shortR = 0.0f, cross = 0.0f, fb = 0.0f, resoAmt = 0.0f;
        if (dlOn)
        {
            const float maxT = (float)dlL_.maxDelay() - 2.0f;
            dlTarget = p.dlSync ? beatsToSamples(divisionBeats(p.dlDiv), bpm, sr_) : msToSamples(p.dlTimeMs, sr_);
            dlTarget = clamp(dlTarget, 2.0f, maxT);
            shortL = p.dlRatio < 0.0f ? -p.dlRatio : 0.0f; shortR = p.dlRatio > 0.0f ? p.dlRatio : 0.0f;
            cross = p.dlWidth;
            fb = clamp(p.dlFb, 0.0f, 0.92f);
            resoAmt = p.dlReso * 0.3f;
            hpA_ = 1.0f - std::exp(-2.0f * kPi * p.dlHpf / sr_);
            lpA_ = 1.0f - std::exp(-2.0f * kPi * p.dlDamp / sr_);
            if (p.dlResoF != resoKey_)
            {
                resoKey_ = p.dlResoF;
                const BiquadCoeffs c = BiquadCoeffs::bandpass(sr_, p.dlResoF, 3.0f);
                resoBq_[0].setCoeffs(c); resoBq_[1].setCoeffs(c);
            }
            if (!dlWas_) { dlL_.reset(); dlR_.reset(); hpS_[0] = hpS_[1] = lpS_[0] = lpS_[1] = 0.0f; dlT_ = dlTarget; dlMix_ = p.dlMix; }
        }
        dlWas_ = dlOn;

        for (int i = 0; i < n; ++i)
        {
            float l = L[i], r = R[i];

            if (eqOn)
            {
                eqOut_ += (eqOutT_ - eqOut_) * 0.002f;
                l = eqHi_[0].process(eqMid_[0].process(eqLo_[0].process(l))) * eqOut_;
                r = eqHi_[1].process(eqMid_[1].process(eqLo_[1].process(r))) * eqOut_;
            }

            if (phOn)
            {
                phPh_ = wrapPhase(phPh_ + phInc);
                if ((phCnt_++ & 7) == 0)
                    for (int ch = 0; ch < 2; ++ch)
                    {
                        const float f = clamp(p.phCenter * std::exp2(p.phDepth * 2.5f * fastSin01(phPh_ + 0.25f * (float)ch)), 30.0f, sr_ * 0.4f);
                        const float t = std::tan(kPi * f / sr_);
                        phA_[ch] = (t - 1.0f) / (t + 1.0f);
                    }
                phMix_ += (phMixT - phMix_) * 0.002f;
                float* io[2] = {&l, &r};
                for (int ch = 0; ch < 2; ++ch)
                {
                    const float in = *io[ch];
                    float sig = in + p.phFb * phFbS_[ch];
                    const float a = phA_[ch];
                    for (int st = 0; st < phStages; ++st)
                    {
                        const float y = a * sig + phZ_[ch][st];
                        phZ_[ch][st] = flushDenormal(sig - a * y);
                        sig = y;
                    }
                    phFbS_[ch] = fastTanh(sig);
                    *io[ch] = in + (sig - in) * phMix_;
                }
            }

            if (chOn)
            {
                chPh_ = wrapPhase(chPh_ + chInc); chPh2_ = wrapPhase(chPh2_ + chInc * 1.37f);
                const float inL = l, inR = r;
                chL_.write(inL); chR_.write(inR);
                const float aL = chL_.readLinear(chBase + chExc * fastSin01(chPh_));
                const float aR = chR_.readLinear(chBase + chExc * fastSin01(chPh_ + chSpread));
                const float bL = chL_.readLinear(chBase * 0.8f + chExc * fastSin01(chPh2_));
                const float bR = chR_.readLinear(chBase * 0.8f + chExc * fastSin01(chPh2_ + chSpread));
                const float norm = 1.0f / (1.0f + p.chInt);
                chMix_ += (p.chMix - chMix_) * 0.002f;
                l = inL + (((aL + p.chInt * bL) * norm) - inL) * chMix_;
                r = inR + (((aR + p.chInt * bR) * norm) - inR) * chMix_;
            }

            if (dlOn)
            {
                dlT_ += (dlTarget - dlT_) * 0.0008f;
                const float dL = dlL_.readLinear(dlT_ * (1.0f - shortL));
                const float dR = dlR_.readLinear(dlT_ * (1.0f - shortR));
                const float fl = loopFilter(0, dL * (1.0f - cross) + dR * cross, resoAmt);
                const float fr = loopFilter(1, dR * (1.0f - cross) + dL * cross, resoAmt);
                dlL_.write(l + fb * fl);
                dlR_.write(r * (1.0f - cross) + fb * fr);
                dlMix_ += (p.dlMix - dlMix_) * 0.002f;
                l += (dL - l) * dlMix_;
                r += (dR - r) * dlMix_;
            }
            L[i] = softClip(l); R[i] = softClip(r);
        }
    }

private:
    float loopFilter(int ch, float x, float resoAmt)
    {
        using namespace mpc::dsp;
        hpS_[ch] = flushDenormal(hpS_[ch] + hpA_ * (x - hpS_[ch]));
        const float h = x - hpS_[ch];
        lpS_[ch] = flushDenormal(lpS_[ch] + lpA_ * (h - lpS_[ch]));
        float y = lpS_[ch];
        if (resoAmt > 0.0f) y += resoAmt * resoBq_[ch].process(h);
        return fastTanh(y);
    }

    using Biquad = mpc::dsp::Biquad;
    using BiquadCoeffs = mpc::dsp::BiquadCoeffs;
    using DelayLine = mpc::dsp::DelayLine;

    float sr_ = 44100.0f;
    Biquad eqLo_[2], eqMid_[2], eqHi_[2];
    float eqKey_[7] = {-1, 0, 0, 0, 0, 0, 0};
    float eqOut_ = 1.0f, eqOutT_ = 1.0f;
    DelayLine chL_, chR_, dlL_, dlR_;
    float chPh_ = 0.0f, chPh2_ = 0.25f, chMix_ = 0.5f;
    float dlT_ = -1.0f, dlMix_ = 0.3f, hpA_ = 0.01f, lpA_ = 0.5f, hpS_[2] = {0, 0}, lpS_[2] = {0, 0}, resoKey_ = -1.0f;
    Biquad resoBq_[2];
    bool eqWas_ = false, phWas_ = false, chWas_ = false, dlWas_ = false;
    float phZ_[2][12] = {{0}}, phFbS_[2] = {0, 0}, phA_[2] = {0, 0}, phPh_ = 0.0f, phMix_ = 0.5f;
    int phCnt_ = 0;
};

} // namespace big

#endif
