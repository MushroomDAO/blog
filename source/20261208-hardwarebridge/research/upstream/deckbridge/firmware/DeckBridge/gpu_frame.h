#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>

// Exact native read-only PCI report, no compute-ready inference.
constexpr size_t GPU_WORDS=64;
constexpr size_t GPU_DMA_WORDS=48;
constexpr size_t GPU_MEM_WORDS=40;
constexpr size_t GPU_REG_WORDS=32;
constexpr size_t GPU_LEGACY_WORDS=20;
constexpr size_t GPU_HEX_BYTES=GPU_WORDS*8;
struct GpuFrame { uint32_t words[GPU_WORDS]; char hex[GPU_HEX_BYTES+1]; };
inline int gpuDigit(char c) {
    if(c>='0'&&c<='9')return c-'0';
    if(c>='a'&&c<='f')return c-'a'+10;
    return -1;
}
inline bool parseGpuFrame(const char* line,size_t length,GpuFrame& out) {
    constexpr char prefix[]="DLOG gpu:";
    constexpr size_t n=sizeof(prefix)-1;
    if(!line||(length!=n+GPU_HEX_BYTES&&length!=n+GPU_DMA_WORDS*8&&length!=n+GPU_MEM_WORDS*8&&length!=n+GPU_REG_WORDS*8&&length!=n+GPU_LEGACY_WORDS*8)||memcmp(line,prefix,n))return false;
    const size_t count=(length-n)/8;
    GpuFrame tmp{};
    for(size_t i=0;i<count;i++){
        uint32_t v=0;
        for(size_t j=0;j<8;j++){
            int d=gpuDigit(line[n+i*8+j]);
            if(d<0)return false;
            v=(v<<4)|static_cast<unsigned>(d);
        }
        tmp.words[i]=v;
    }
    auto* a=tmp.words;
    if(a[3]||a[1]>65536||a[0]>3)return false;
    if(a[0]==1){
        if(a[1]!=1||a[2]>65535||a[4]!=0x163f1002||
            (a[6]>>8)!=0x030000||(a[7]&0x007f0000))return false;
    } else {
        if(a[2]!=0xffffffffu||(a[0]==0&&a[1]!=0)||
           (a[0]==2&&a[1]<2)||(a[0]==3&&a[1]!=1))return false;
        for(size_t i=4;i<GPU_LEGACY_WORDS;i++)if(a[i])return false;
    }
    if(count>=GPU_REG_WORDS){
        const auto* r=a+20;
        if(r[0]>4)return false;
        if(r[0]==1){
            if(a[0]!=1||r[1]!=a[2]||r[2]!=a[13]||r[6]!=a[13]||
                r[3]||r[5]||!r[2]||(r[2]&15)||((a[12]&7)==4)||
                !(a[5]&2)||r[4]<0x8014||r[4]>0x1000000||
                (r[4]&(r[4]-1))||(r[2]&(r[4]-1))||
                uint64_t(r[2])+r[4]>0x100000000ull||
                r[7]==0xffffffffu||r[8]==0xffffffffu||r[9]||r[10]||r[11])return false;
        }else for(size_t i=1;i<12;i++)if(r[i])return false;
    }
    if(count>=GPU_MEM_WORDS){
        const auto* m=a+32;
        if(m[0]>3||(m[0]==0&&count<GPU_DMA_WORDS))return false;
        if(m[0]==1){
            if(m[1]!=49152||m[2]!=4||m[3]!=6||m[4]!=2||m[5]!=22||m[6]!=44||m[7]!=1)return false;
        }else for(size_t i=1;i<8;i++)if(m[i])return false;
    }
    if(count>=GPU_DMA_WORDS){
        const auto* d=a+40;
        if(d[0]>6||(d[0]==0&&count!=GPU_WORDS))return false;
        if(d[0]==1){
            const uint64_t addr=uint64_t(d[2])|(uint64_t(d[3])<<32);
            if(a[0]!=1||a[20]!=1||d[1]!=a[2]||!addr||(addr&4095)||
                addr>0x1000000000000ull-49152||d[4]!=49152||
                d[5]!=4||d[6]!=1||d[7]>1)return false;
        }else for(size_t i=1;i<8;i++)if(d[i])return false;
    }
    if(count==GPU_WORDS){
        const auto* i=a+48;
        if(i[0]<1||i[0]>7)return false;
        if(i[0]==1){
            const uint64_t base=uint64_t(i[6])|(uint64_t(i[7])<<32);
            const uint64_t capbase=uint64_t(i[9]&0xffffc000u)|(uint64_t(i[10])<<32);
            if(a[0]!=1||i[1]!=a[2]||i[2]>65535||i[3]>65535||
                (i[4]!=0x10&&i[4]!=0x11&&i[4]!=0x40)||
                i[5]<0x40||i[5]>0xf0||(i[5]&3)||!base||(base&0x3fff)||
                base>=(1ull<<52)||base!=capbase||(i[8]&0x700ff)!=0x3000f||
                i[11]<1||i[11]>3)return false;
            if(i[11]==1){
                if(!(i[9]&1)||base<0xfe000000ull||base>0xffffc000ull||
                    (i[12]==0xffffffffu&&i[13]==0xffffffffu)||
                    (i[14]==0xffffffffu&&i[15]==0xffffffffu))return false;
            }else if(i[12]||i[13]||i[14]||i[15])return false;
        }else for(size_t j=1;j<16;j++)if(i[j])return false;
    }
    memcpy(tmp.hex,line+n,length-n);
    out=tmp;return true;
}
