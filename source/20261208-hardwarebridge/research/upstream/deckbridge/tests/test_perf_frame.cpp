#include <cassert>
#include <cstdio>
#include <cstring>
#include "perf_frame.h"
int main(){
    char line[160];
    snprintf(line,sizeof(line),"DLOG perf:1234567890abcdef:%016llx%016llx%016llx%016llx%016llx%016llx",
        13ull,9ull,397480000ull,361210000ull,1ull,512ull);
    PerfFrame p{};
    assert(parsePerfFrame(line,strlen(line),p));
    assert(!strcmp(p.nonce,"1234567890abcdef")&&p.values[0]==13&&p.values[1]==9&&p.values[5]==512);
    assert(!p.hasQ4Mode);
    size_t old=strlen(line);strcat(line,"0000000000000001");
    assert(parsePerfFrame(line,strlen(line),p)&&p.hasQ4Mode&&p.values[6]==1);
    line[strlen(line)-1]='2';assert(!parsePerfFrame(line,strlen(line),p));line[old]=0;
    auto length=strlen(line);
    assert(!parsePerfFrame(line,length-1,p));
    line[10]='X';assert(!parsePerfFrame(line,length,p));line[10]='1';
    line[length-1]='z';assert(!parsePerfFrame(line,length,p));
}
