#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
// Portable exact frame parser; caller binds job, current model, USB link/build.
struct PerfFrame {
    char nonce[17];
    uint64_t values[7]; // prompt, generated, prefill ns, decode ns, cores, ctx, Q4 mode
    bool hasQ4Mode; // older six-value frames did not report selection
};
inline int perfDigit(char c) {
    if(c>='0'&&c<='9')return c-'0';
    if(c>='a'&&c<='f')return c-'a'+10;
    return -1;
}
inline bool parsePerfFrame(const char* line,size_t length,PerfFrame& out){
    constexpr char prefix[]="DLOG perf:";
    constexpr size_t n=sizeof(prefix)-1;
    if(!line||(length!=n+16+1+96&&length!=n+16+1+112)||memcmp(line,prefix,n)||line[n+16]!=':')return false;
    PerfFrame temp{};
    temp.hasQ4Mode=length==n+16+1+112;
    for(size_t i=0;i<16;i++)if(perfDigit(line[n+i])<0)return false;
    memcpy(temp.nonce,line+n,16);
    for(size_t i=0;i<(temp.hasQ4Mode?7u:6u);i++){
        uint64_t v=0;
        for(size_t j=0;j<16;j++){
            int d=perfDigit(line[n+17+i*16+j]);
            if(d<0)return false;
            v=(v<<4)|static_cast<unsigned>(d);
        }
        temp.values[i]=v;
    }
    if(!temp.values[1]||!temp.values[2]||!temp.values[3]||!temp.values[4]||
       temp.values[4]>8||!temp.values[5]||temp.values[0]>temp.values[5]||
       temp.values[1]>temp.values[5]||(temp.hasQ4Mode&&temp.values[6]>1))return false;
    out=temp;return true;
}
