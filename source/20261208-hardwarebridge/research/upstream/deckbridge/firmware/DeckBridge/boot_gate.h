#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
// Caller serializes state transitions. A receiving buffer is owned by the
// upload handler until finish; an exposed buffer is immutable until retire.
class BootGate {
    const bool wait_for_host;
    uint32_t bootstrap_deadline=0;
public:
    explicit BootGate(bool wait_for_host=false):wait_for_host(wait_for_host){}
    enum State { Empty, Armed, Receiving, Ready, Exposed };
    State state=Empty;
    uint32_t epoch=0,deadline=0;
    bool cancelled=false;
    bool automatic=false,bootstrap_spent=false;
    static constexpr uint32_t bootstrap_window_ms=300000u;
    bool bootstrap_expired(uint32_t now) const {
        if(!wait_for_host)return now>=bootstrap_window_ms;
        return automatic&&static_cast<int32_t>(bootstrap_deadline-now)<=0;
    }
    bool expire_bootstrap(uint32_t now) {
        if(!bootstrap_expired(now))return false;
        bootstrap_spent=true;
        return automatic&&cancel();
    }
    bool bootstrap_available(uint32_t now) {
        expire(now);
        return !bootstrap_expired(now)&&!bootstrap_spent&&state==Empty;
    }
    bool begin_bootstrap(uint32_t now,const char* approved,const char* requested) {
        if(!approved||!requested||strlen(approved)!=64||strcmp(approved,requested)||
           !bootstrap_available(now))return false;
        bootstrap_spent=true;automatic=true;cancelled=false;state=Receiving;
        bootstrap_deadline=now+bootstrap_window_ms;
        return true;
    }
    bool bootstrap_ready(uint32_t now) const {
        return !bootstrap_expired(now)&&automatic&&state==Ready;
    }
    bool live(uint32_t now) const {
        return state==Armed && static_cast<int32_t>(deadline-now)>0;
    }
    void expire(uint32_t now) { if(state==Armed&&!live(now))state=Empty; }
    bool arm(uint32_t now,uint32_t next) {
        expire(now);
        if(state!=Empty||!next)return false;
        epoch=next;deadline=now+60000u;cancelled=false;automatic=false;state=Armed;return true;
    }
    bool begin(uint32_t now,uint32_t expected) {
        expire(now);
        if(!live(now)||epoch!=expected)return false;
        state=Receiving;return true;
    }
    bool finish(bool verified) {
        if(state!=Receiving)return false;
        bool ok=verified&&!cancelled;
        state=ok?Ready:Empty;cancelled=false;if(!ok)automatic=false;return ok;
    }
    // Return true if the caller may free the unexposed ready buffer.
    bool cancel(bool revoke_bootstrap=false) {
        if(revoke_bootstrap)bootstrap_spent=true;
        if(state==Receiving){cancelled=true;return false;}
        if(state==Ready){state=Empty;automatic=false;return true;}
        if(state==Armed)state=Empty;
        return false; // exposed is NEVER freed by cancel or network loss
    }
    bool expose(bool auto_expose=false){
        if(state!=Ready||automatic!=auto_expose)return false;
        state=Exposed;automatic=false;return true;
    }
    bool retire(bool disconnected){
        if(state!=Exposed||!disconnected)return false;
        state=Empty;return true;
    }
};
constexpr size_t DB_BOOT_SIZE=4u*1024u*1024u;
constexpr uint32_t DB_BOOT_SECTORS=DB_BOOT_SIZE/512u;
inline bool db_boot_bounds(uint32_t lba,uint32_t offset,size_t size,uint64_t& pos){
    if(lba>=DB_BOOT_SECTORS||offset>=512||!size)return false;
    pos=uint64_t(lba)*512+offset;
    return size<=DB_BOOT_SIZE-pos;
}
inline bool db_boot_sectors(const uint8_t* p,const uint8_t* fat){
    if(!p||!fat||p[510]!=0x55||p[511]!=0xaa||
       p[450]!=0xef||p[454]!=0||p[455]!=8||p[456]!=0||p[457]!=0||
       p[458]!=0||p[459]!=24||p[460]!=0||p[461]!=0)return false;
    return fat[510]==0x55&&fat[511]==0xaa;
}
inline bool db_boot_mbr(const uint8_t* p,size_t n){
    return p&&n==DB_BOOT_SIZE&&db_boot_sectors(p,p+1048576);
}
