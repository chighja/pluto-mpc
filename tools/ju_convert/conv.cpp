#include "params.h"
#include <cstdio>
#include <cmath>
#include <algorithm>
using namespace j8;
static float cl(float x,float a,float b){return x<a?a:(x>b?b:x);}
int main(){
  static Patch bank[64]; applyFactory(bank,64);
  const char* banks[8]={"Bass","Pad","Strings","Brass","Keys","Lead","Bell","FX"};
  for(int i=0;i<64;i++){
    const Patch& p=bank[i]; const uint8_t* v=p.v;
    float pw=0.5f-0.45f*v[P_VM_PW]/255.f; 
    float lfoPW=0; if(v[P_VM_PWMODE]==PW_LFO){lfoPW=cl(v[P_VM_PW]/255.f*0.5f,0,1); pw=0.5f;}
    int w2=v[P_V2_WAVE]; float mix=v[P_MIX]/255.f; float noise=0,l1=(1-mix)*100,l2=mix*100;
    int o2w = w2==V2_SINE?0:(w2==V2_SAW?1:2);
    if(w2==V2_NOISE){noise=mix*100; l2=0; o2w=1;}
    int mode = v[P_ASSIGN]==AS_UNISON?2:(v[P_ASSIGN]==AS_SOLO?3:0);
    bool e2filt = v[P_VCF_ENVSEL]==1;
    const uint8_t* fe = e2filt? &v[P_E2_A]: &v[P_E1_A];  // A D S R contiguous
    float envAmt=cl(mapVcfEnvOct(v[P_VCF_ENV])/6.f*100.f,0,100)*(v[P_E1_POL]?-1:1);
    float xm = v[P_V1_XMOD]? (std::pow(2.f,mapXmodOct(v[P_V1_XMOD]))-1.f)/1.5f*100.f:0;
    float envPit = mapVcoEnvOct(v[P_VM_ENV])*12.f*(v[P_E1_POL]?-1:1);
    auto A=[&](uint8_t b){return cl(mapAttack(b)*1000.f,1,5000);};
    auto D=[&](uint8_t b){return cl(mapDecay(b)*2000.f,1,5000);};
    printf("%d|%s|%d|%d|", i, p.name, i/8, i%8);
    printf("Mode=%d Porta=0 Legato=1 O1Range=%d O1Wave=%d O1PW=%.1f O2Range=%d O2Wave=%d O2PW=%.1f O2Tune=%.1f Sync=%d XMod=%.1f O1Level=%.1f O2Level=%.1f Noise=%.1f EnvPitch=%.2f EnvDest=%d Hpf=%.1f Cutoff=%.1f Reso=%.1f Slope=%d EnvAmt=%.1f KeyFollow=%.1f ",
      mode, v[P_V1_RANGE]+1, v[P_V1_WAVE], pw*100, v[P_V2_RANGE]+1, o2w, pw*100, mapV2TuneCents(v[P_V2_TUNE]), v[P_V2_SYNC], xm, l1,l2,noise, envPit, v[P_VM_DEST]==DEST_VCO2?1:0,
      std::max(20.f,mapHpf(v[P_HPF])), mapCutoff(v[P_VCF_CUT]), v[P_VCF_RES]/255.f*100.f, v[P_VCF_SLOPE], envAmt, cl(v[P_VCF_KEY]/255.f*120.f,0,150));
    printf("FAttack=%.1f FDecay=%.1f FSustain=%.1f FRelease=%.1f AAttack=%.1f ADecay=%.1f ASustain=%.1f ARelease=%.1f ",
      A(fe[0]),D(fe[1]),fe[2]/255.f*100,D(fe[3]), A(v[P_E2_A]),D(v[P_E2_D]),v[P_E2_S]/255.f*100,D(v[P_E2_R]));
    printf("LfoShape=%d LfoRate=%.2f LfoDelay=%.0f LfoPitch=%.2f LfoPW=%.1f LfoFilter=%.1f LfoAmp=%.1f ChOn=%d\n",
      v[P_LFO_WAVE], cl(mapLfoRate(v[P_LFO_RATE]),0.1f,30.f), mapLfoDelay(v[P_LFO_DELAY])*1000.f, mapVcoLfoOct(v[P_VM_LFO])*12.f, lfoPW*100, cl(mapVcfLfoOct(v[P_VCF_LFO])/3.f*100.f,0,100), v[P_VCA_LFO]/3.f*100.f, p.fx.mfxOn?1:0);
  }
}
