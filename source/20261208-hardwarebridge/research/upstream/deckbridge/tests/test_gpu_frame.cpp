#include <cassert>
#include <cstdio>
#include <cstring>
#include "gpu_frame.h"
int main(){
    uint32_t words[20]={1,1,0x400,0,0x163f1002,6,0x030000ae,0};
    char text[536]="DLOG gpu:";
    for(unsigned i=0;i<20;i++)snprintf(text+9+i*8,9,"%08x",words[i]);
    GpuFrame frame{};
    assert(parseGpuFrame(text,169,frame)&&frame.words[2]==0x400);
    assert(!parseGpuFrame(text,168,frame));
    text[9+4*8]='9';assert(!parseGpuFrame(text,169,frame));
    memset(words,0,sizeof(words));words[2]=0xffffffffu;
    for(unsigned i=0;i<20;i++)snprintf(text+9+i*8,9,"%08x",words[i]);
    assert(parseGpuFrame(text,169,frame)&&!frame.words[0]);
    text[9+8+7]='1';assert(!parseGpuFrame(text,169,frame));
    uint32_t ext[32]={1,1,0x400,0,0x163f1002,6,0x030000ae,0};
    ext[13]=0xf0000000;ext[20]=1;ext[21]=0x400;ext[22]=ext[26]=ext[13];
    ext[24]=0x80000;ext[27]=0x1234;ext[28]=0x5678;
    for(unsigned i=0;i<32;i++)snprintf(text+9+i*8,9,"%08x",ext[i]);
    assert(parseGpuFrame(text,265,frame)&&frame.words[24]==0x80000);
    text[9+21*8+7]='1';assert(!parseGpuFrame(text,265,frame));
    uint32_t mem[40]={};
    memcpy(mem,ext,sizeof(ext));
    const uint32_t workspace[8]={1,49152,4,6,2,22,44,1};
    memcpy(mem+32,workspace,sizeof(workspace));
    for(unsigned i=0;i<40;i++)snprintf(text+9+i*8,9,"%08x",mem[i]);
    assert(parseGpuFrame(text,329,frame)&&frame.words[33]==49152);
    mem[39]=0;
    for(unsigned i=0;i<40;i++)snprintf(text+9+i*8,9,"%08x",mem[i]);
    assert(!parseGpuFrame(text,329,frame));
    uint32_t trial[48]={};
    memcpy(trial,ext,sizeof(ext));
    trial[40]=1;trial[41]=0x400;trial[42]=0x12345000;trial[43]=2;
    trial[44]=49152;trial[45]=4;trial[46]=1;
    for(unsigned i=0;i<48;i++)snprintf(text+9+i*8,9,"%08x",trial[i]);
    assert(parseGpuFrame(text,393,frame)&&frame.words[46]==1);
    trial[46]=0;
    for(unsigned i=0;i<48;i++)snprintf(text+9+i*8,9,"%08x",trial[i]);
    assert(!parseGpuFrame(text,393,frame));
    uint32_t native[64]={};
    memcpy(native,ext,sizeof(ext));
    const uint32_t iommu[16]={1,0x400,0x400,2,0x11,0x40,0xfed90000,0,
        0x000b000f,0xfed90001,0,1,1,0,0,0};
    memcpy(native+48,iommu,sizeof(iommu));
    for(unsigned i=0;i<64;i++)snprintf(text+9+i*8,9,"%08x",native[i]);
    assert(parseGpuFrame(text,521,frame)&&frame.words[60]==1);
    native[57]&=~1u;
    for(unsigned i=0;i<64;i++)snprintf(text+9+i*8,9,"%08x",native[i]);
    assert(!parseGpuFrame(text,521,frame));
}
