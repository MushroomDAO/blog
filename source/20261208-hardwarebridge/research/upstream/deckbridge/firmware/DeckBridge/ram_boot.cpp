#include <Arduino.h>
#include <esp_heap_caps.h>
#include <esp_random.h>
#include <mbedtls/sha256.h>
#include <atomic>
#include <cstring>
#include <memory>
#include <new>
#include <utility>
#include "local_config.h"
#include "boot_image.h"
#include "boot_memory_reserve.h"
#include "ram_boot.h"

#ifndef HWBRIDGE_RAM_BOOT
#define HWBRIDGE_RAM_BOOT 0
#endif
#ifndef HWBRIDGE_AUTO_BOOT_SHA256
#define HWBRIDGE_AUTO_BOOT_SHA256 ""
#endif
#ifndef HWBRIDGE_AUTO_BOOT_WAIT_FOR_HOST
#define HWBRIDGE_AUTO_BOOT_WAIT_FOR_HOST 0
#endif
namespace ram_boot {
namespace {
SemaphoreHandle_t mutex=nullptr;
BootGate gate(HWBRIDGE_AUTO_BOOT_WAIT_FOR_HOST != 0);
constexpr char bootstrapSha[] = HWBRIDGE_AUTO_BOOT_SHA256;
uint32_t bootstrapLink=0;
std::atomic<bool> bootstrapRevoked{false};
std::atomic<uint32_t> bootstrapNetworkRevision{0};
uint32_t bootstrapUploadRevision=0;
const char* bootstrapError="";
struct BootImageRelease {
    void operator()(BootImage* image) const {
        image->~BootImage();
        heap_caps_free(image);
    }
};
struct Capsule {
    std::unique_ptr<BootImage, BootImageRelease> image;
    char sha[65]={},source[41]={},build[41]={};
    size_t wirePages=0;
};
Capsule active, next;
std::atomic<uint32_t> readEpoch{0};
std::atomic<uint32_t> nextRevision{0};
bool receivingNext=false;
uint32_t nextOwnerReads=0,nextOwnerRevision=0;
bool take(){return mutex&&xSemaphoreTake(mutex,pdMS_TO_TICKS(100))==pdTRUE;}
void give(){xSemaphoreGive(mutex);}
void clear(){active=Capsule{};}
bool bootstrap_interrupted(){
    return bootstrapRevoked.load()||bootstrapUploadRevision!=bootstrapNetworkRevision.load();
}
bool hex(const char* s,size_t n){return strlen(s)==n&&strspn(s,"0123456789abcdef")==n;}
bool header(httpd_req_t* r,const char* key,char* out,size_t size){
    return httpd_req_get_hdr_value_len(r,key)==size-1 &&
        httpd_req_get_hdr_value_str(r,key,out,size)==ESP_OK;
}
esp_err_t response(httpd_req_t* r,const char* status,const char* json){
    httpd_resp_set_status(r,status);httpd_resp_set_type(r,"application/json");
    httpd_resp_set_hdr(r,"Cache-Control","no-store");return httpd_resp_sendstr(r,json);
}
bool cancelled(){
    if(!take())return true;
    gate.expire_bootstrap(millis());
    bool stop=gate.state!=BootGate::Receiving||gate.cancelled||
              (gate.automatic&&bootstrap_interrupted());
    give();return stop;
}
bool exposed(const char *sha,const char *build) {
    return gate.state==BootGate::Exposed && active.image &&
           strcmp(sha,active.sha)==0 && strcmp(build,active.build)==0;
}
constexpr uint32_t boot_heap_caps=MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT;
void *allocate_page(size_t size) {
    return heap_caps_malloc(size,boot_heap_caps);
}
BootMemoryReserve firstUpload(allocate_page,heap_caps_free,sizeof(BootImage),BootImage::page_bytes);
struct HeapSnapshot { unsigned total, free_bytes, largest; };
HeapSnapshot startupHeap[4]={};
const char* memoryInitError="not_initialized";
HeapSnapshot heap_snapshot() {
    return {static_cast<unsigned>(heap_caps_get_total_size(boot_heap_caps)),
            static_cast<unsigned>(heap_caps_get_free_size(boot_heap_caps)),
            static_cast<unsigned>(heap_caps_get_largest_free_block(boot_heap_caps))};
}
void format_memory(char* out,size_t n) {
    const auto now=heap_snapshot();
    const auto a=startupHeap[0],b=startupHeap[1],c=startupHeap[2],d=startupHeap[3];
    snprintf(out,n,R"({"detected":%s,"init_error":"%s","before_board":[%u,%u,%u],"before_camera":[%u,%u,%u],"after_camera":[%u,%u,%u],"after_wifi_setup":[%u,%u,%u],"now":[%u,%u,%u]})",
        psramFound()?"true":"false",memoryInitError,
        a.total,a.free_bytes,a.largest,b.total,b.free_bytes,b.largest,
        c.total,c.free_bytes,c.largest,d.total,d.free_bytes,d.largest,
        now.total,now.free_bytes,now.largest);
}
bool capsule_headers(httpd_req_t* r,const char* boot_id,Capsule& candidate) {
    char boot[17];
    constexpr char sparseFormat[]="sparse-pages-v1";
    const size_t formatLength=httpd_req_get_hdr_value_len(r,"X-Image-Format");
    if(formatLength){
        char format[sizeof(sparseFormat)];
        constexpr size_t record=BootImage::page_bytes+2;
        if(!header(r,"X-Image-Format",format,sizeof(format)) || strcmp(format,sparseFormat) ||
           r->content_len<2*record || r->content_len>=DB_BOOT_SIZE || r->content_len%record)
            return false;
        candidate.wirePages=r->content_len/record;
    }else if(r->content_len!=DB_BOOT_SIZE){
        return false;
    }
    if(!header(r,"X-Image-SHA256",candidate.sha,sizeof(candidate.sha)) ||
       !header(r,"X-Source-Commit",candidate.source,sizeof(candidate.source)) ||
       !header(r,"X-Boot-Id",boot,sizeof(boot)) || strcmp(boot,boot_id) ||
       !hex(candidate.sha,64) || !hex(candidate.source,40)) return false;
    if(httpd_req_get_hdr_value_len(r,"X-Build-Id")==0) {
        memcpy(candidate.build,candidate.source,sizeof(candidate.build));
        return true;
    }
    return header(r,"X-Build-Id",candidate.build,sizeof(candidate.build)) && hex(candidate.build,40);
}
template<typename Interrupted>
const char* receive_capsule(httpd_req_t* r,Capsule& candidate,Interrupted interrupted) {
    // Use the pre-network reservation once; subsequent uploads allocate
    // from the same explicit PSRAM heap, not TLS's internal heap.
    void* indexStorage=firstUpload.take_index();
    if(!indexStorage) return "image_index_allocation_failed";
    candidate.image.reset(new(indexStorage) BootImage(allocate_page,heap_caps_free));
    constexpr size_t pageBytes=BootImage::page_bytes;
    constexpr size_t pageCount=DB_BOOT_SIZE/pageBytes;
    std::unique_ptr<uint8_t,decltype(&heap_caps_free)> page(
        static_cast<uint8_t *>(firstUpload.take_scratch()),heap_caps_free);
    if(!page) return "upload_buffer_allocation_failed";

    const uint32_t start=millis();
    const auto receive=[&](uint8_t *out,size_t bytes){
        while(bytes){
            if(interrupted()) return "interrupted";
            if(uint32_t(millis()-start)>120000u) return "upload_timeout";
            const int n=httpd_req_recv(r,reinterpret_cast<char *>(out),bytes);
            if(n==HTTPD_SOCK_ERR_TIMEOUT) continue;
            if(n<=0 || size_t(n)>bytes) return "upload_read_failed";
            out+=n;
            bytes-=n;
        }
        return static_cast<const char*>(nullptr);
    };

    uint8_t digest[32];
    mbedtls_sha256_context ctx;
    mbedtls_sha256_init(&ctx);
    const char* error=mbedtls_sha256_starts(&ctx,0)==0?nullptr:"hash_failed";
    const bool sparse=candidate.wirePages!=0;
    size_t remaining=candidate.wirePages,nextPage=pageCount;
    for(size_t index=0;!error && index<pageCount;++index){
        if(sparse && nextPage==pageCount && remaining){
            uint8_t number[2];
            error=receive(number,sizeof(number));
            if(error) break;
            nextPage=number[0] | (size_t(number[1])<<8);
            if(nextPage<index || nextPage>=pageCount){error="invalid_sparse_page";break;}
        }
        if(!sparse || nextPage==index){
            error=receive(page.get(),pageBytes);
            if(error) break;
            if(!candidate.image->store_page(index,page.get())){error="image_page_allocation_failed";break;}
            if(sparse){--remaining;nextPage=pageCount;}
        }else{
            memset(page.get(),0,pageBytes);
        }
        if(mbedtls_sha256_update(&ctx,page.get(),pageBytes)!=0)error="hash_failed";
    }
    if(!error){
        if(remaining||!candidate.image->bootable_layout())error="invalid_layout";
        else if(mbedtls_sha256_finish(&ctx,digest)!=0)error="hash_failed";
    }
    mbedtls_sha256_free(&ctx);
    if(error)return error;
    const char digits[]="0123456789abcdef";
    for(size_t i=0;i<sizeof(digest);i++){
        if(candidate.sha[2*i]!=digits[digest[i]>>4] || candidate.sha[2*i+1]!=digits[digest[i]&15])
            return "digest_mismatch";
    }
    return nullptr;
}
}
const char* name(BootGate::State s){
    switch(s){case BootGate::Empty:return "empty";case BootGate::Armed:return "armed";
    case BootGate::Receiving:return "receiving";case BootGate::Ready:return "ready";
    case BootGate::Exposed:return "exposed";}return "error";
}
void capture_memory(unsigned phase) {
    if(phase<4)startupHeap[phase]=heap_snapshot();
}
bool init(){
#if HWBRIDGE_RAM_BOOT
    if(mutex)return true;
    if(!psramFound()){memoryInitError="psram_not_detected";return false;}
    if(!heap_caps_get_total_size(boot_heap_caps)){memoryInitError="psram_heap_missing";return false;}
    if(!firstUpload.prepare()){memoryInitError="early_reservation_failed";return false;}
    // Require a real page allocation too; detection alone is not readiness.
    void* probe=allocate_page(BootImage::page_bytes);
    if(!probe){firstUpload.clear();memoryInitError="early_page_probe_failed";return false;}
    heap_caps_free(probe);
    mutex=xSemaphoreCreateMutex();
    if(!mutex){firstUpload.clear();memoryInitError="mutex_allocation_failed";return false;}
    memoryInitError="";
#else
    memoryInitError="disabled_by_build";
#endif
    return mutex!=nullptr;
}
bool available(){return mutex!=nullptr;}
bool matches_exposed(const char *sha, const char *build) {
    if (!take()) return false;
    const bool matches = exposed(sha,build);
    give();
    return matches;
}
bool empty(){
    if(!mutex)return true;
    if(!take())return false;
    gate.expire(millis());
    if(gate.expire_bootstrap(millis()))clear();
    bool v=gate.state==BootGate::Empty;give();return v;
}
void arm(){
    if(!take())return;
    uint32_t epoch=esp_random();if(!epoch)epoch=1;
    gate.arm(millis(),epoch);give();
}
void cancel(bool revoke_bootstrap){
    if(revoke_bootstrap)bootstrapRevoked.store(true);
    else bootstrapNetworkRevision.fetch_add(1);
    invalidate_next();
    if(!take())return;
    if(gate.automatic&&!*bootstrapError)bootstrapError=revoke_bootstrap?"stopped":"network_lost";
    if(gate.cancel(revoke_bootstrap))clear();
    next=Capsule{};
    give();
}
void cancel_bootstrap(){
    bootstrapRevoked.store(true);
    if(!take())return;
    if(gate.automatic&&!*bootstrapError)bootstrapError="stopped";
    gate.bootstrap_spent=true;
    if(gate.automatic&&gate.cancel())clear();
    give();
}
bool bootstrap_ready(uint32_t link,bool eligible){
    if(sizeof(bootstrapSha)!=65)return false;
    if(!take())return false;
    const uint32_t now=millis();
    if(gate.automatic&&gate.bootstrap_expired(now)&&!*bootstrapError)bootstrapError="expired";
    if(gate.expire_bootstrap(now))clear();
    if(gate.automatic&&(!eligible||bootstrapLink!=link||bootstrap_interrupted())){
        if(!*bootstrapError)bootstrapError=bootstrapLink!=link?"usb_link_changed":
            bootstrap_interrupted()?"interrupted":"media_unavailable";
        if(gate.cancel())clear();
    }
    const bool ready=gate.bootstrap_ready(now);
    give();return ready;
}
bool expose(bool automatic){
    if(!take())return false;
    if(gate.expire_bootstrap(millis()))clear();
    bool ok=active.image&&(!automatic||!bootstrap_interrupted())&&gate.expose(automatic);
    give();return ok;
}
bool retire(bool disconnected){
    invalidate_next();
    if(!take())return false;
    bool ok=gate.retire(disconnected);if(ok){clear();next=Capsule{};}give();return ok;
}
BootGate::State summary(char sha[65],char commit[41]){
    sha[0]=commit[0]=0;
    if(!take())return BootGate::Empty;
    gate.expire(millis());auto state=gate.state;
    memcpy(sha,active.sha,65);memcpy(commit,active.build,41);give();return state;
}
int32_t read(uint32_t lba,uint32_t offset,void* out,uint32_t size){
    uint64_t pos;
    if(!out||!db_boot_bounds(lba,offset,size,pos)||!take())return -1;
    bool ok=gate.state==BootGate::Exposed&&active.image&&active.image->read(pos,out,size);
    if(ok)readEpoch.fetch_add(1,std::memory_order_relaxed);
    give();return ok?static_cast<int32_t>(size):-1;
}
esp_err_t status(httpd_req_t* r,const char* boot_id){
    char memory[512];
    format_memory(memory,sizeof(memory));
    if(!take()){
        char unavailable[600];
        snprintf(unavailable,sizeof(unavailable),R"({"error":"boot_disabled","psram":%s})",memory);
        return response(r,"503 Service Unavailable",unavailable);
    }
    const uint32_t now=millis();
    gate.expire(now);
    if(gate.expire_bootstrap(now))clear();
    const bool configured=hex(bootstrapSha,64),revoked=bootstrapRevoked.load();
    const bool offered=configured&&!revoked&&gate.bootstrap_available(now);
    const char* bootstrapState=!configured?"disabled":
        revoked?"revoked":(gate.bootstrap_expired(now)||!strcmp(bootstrapError,"expired"))?"expired":
        gate.bootstrap_spent?"consumed":offered?"offered":"busy";
    char out[1360];
    snprintf(out,sizeof(out),
        R"({"boot_id":"%s","state":"%s","epoch":"%08lx","image_bytes":4194304,"sha256":"%s","source_commit":"%s","build_id":"%s","next_sha256":"%s","next_build_id":"%s","sparse_upload":true,"volatile":true,"physical_activation_required":true,"bootstrap_sha256":"%s","bootstrap_state":"%s","bootstrap_error":"%s","psram":%s})",
        boot_id,name(gate.state),static_cast<unsigned long>(gate.epoch),active.sha,active.source,active.build,
        nextOwnerReads==reads() && nextOwnerRevision==next_revision() ? next.sha : "",
        nextOwnerReads==reads() && nextOwnerRevision==next_revision() ? next.build : "",
        offered?bootstrapSha:"",bootstrapState,bootstrapError,memory);
    give();return response(r,"200 OK",out);
}
static esp_err_t stage_capsule(httpd_req_t* r,const char* boot_id,bool automatic,uint32_t link){
    Capsule candidate;
    char expected[65],epoch[9];
    if(!capsule_headers(r,boot_id,candidate) ||
       (!automatic&&(!header(r,"X-Boot-Epoch",epoch,sizeof(epoch))||!hex(epoch,8))))
        return response(r,"400 Bad Request",R"({"error":"invalid_capsule"})");
    memcpy(expected,candidate.sha,sizeof(expected));
    if(!take())return response(r,"503 Service Unavailable",R"({"error":"boot_disabled"})");
    const bool accepted=automatic
        ? !bootstrapRevoked.load()&&hex(bootstrapSha,64)&&gate.begin_bootstrap(millis(),bootstrapSha,candidate.sha)
        : gate.begin(millis(),strtoul(epoch,nullptr,16));
    if(accepted&&automatic){
        bootstrapLink=link;
        bootstrapUploadRevision=bootstrapNetworkRevision.load();
        bootstrapError="";
    }
    give();
    if(!accepted)return response(r,"409 Conflict",automatic
        ? R"({"error":"bootstrap_not_permitted"})" : R"({"error":"physical_arm_required"})");
    const char* error=receive_capsule(r,candidate,cancelled);
    // All holder sections are bounded; finish cannot race a read/expose.
    if(!mutex||xSemaphoreTake(mutex,portMAX_DELAY)!=pdTRUE)return ESP_FAIL;
    gate.expire_bootstrap(millis());
    bool ready=gate.finish(!error&&(!automatic||!bootstrap_interrupted()));
    if(automatic&&!ready&&!*bootstrapError)bootstrapError=error?error:"interrupted";
    if(ready)active=std::move(candidate);
    give();
    if(!ready){
        char detail[160];
        snprintf(detail,sizeof(detail),R"({"error":"stage_failed_or_canceled","detail":"%s"})",error?error:"interrupted");
        return response(r,"409 Conflict",detail);
    }
    char out[200];snprintf(out,sizeof(out),R"({"state":"ready","verified_sha256":"%s","exposed":false,"physical_activation_required":%s})",expected,automatic?"false":"true");
    return response(r,"200 OK",out);
}
esp_err_t stage(httpd_req_t* r,const char* boot_id){return stage_capsule(r,boot_id,false,0);}
esp_err_t bootstrap(httpd_req_t* r,const char* boot_id,uint32_t link){
    return stage_capsule(r,boot_id,true,link);
}

uint32_t reads() { return readEpoch.load(std::memory_order_relaxed); }
uint32_t next_revision() { return nextRevision.load(); }
void invalidate_next() { nextRevision.fetch_add(1); }

esp_err_t stage_next(httpd_req_t* r,const char* boot_id,const RunningCapsule& running) {
    Capsule candidate;
    if(!capsule_headers(r,boot_id,candidate))
        return response(r,"400 Bad Request",R"({"error":"invalid_capsule"})");
    if(!take())return response(r,"503 Service Unavailable",R"({"error":"boot_disabled"})");
    const bool allowed=!receivingNext && exposed(running.sha,running.build) &&
        reads()==running.reads && next_revision()==running.revision &&
        strcmp(running.sha,candidate.sha)!=0;
    if(allowed) receivingNext=true;
    give();
    if(!allowed)return response(r,"409 Conflict",R"({"error":"running_capsule_changed_or_busy"})");
    const char* error=receive_capsule(r,candidate,[&running] {
        return reads()!=running.reads || next_revision()!=running.revision;
    });
    const bool ok=error==nullptr;
    if(xSemaphoreTake(mutex,portMAX_DELAY)!=pdTRUE)return ESP_FAIL;
    receivingNext=false;
    const bool ready=ok && exposed(running.sha,running.build) &&
        reads()==running.reads && next_revision()==running.revision;
    char sha[65]={},build[41]={};
    if(ready){
        next=std::move(candidate);
        nextOwnerReads=running.reads;
        nextOwnerRevision=running.revision;
        memcpy(sha,next.sha,sizeof(sha));
        memcpy(build,next.build,sizeof(build));
    }
    give();
    if(!ready){
        char detail[160];
        snprintf(detail,sizeof(detail),R"({"error":"next_capsule_not_staged","detail":"%s"})",error?error:"interrupted");
        return response(r,"409 Conflict",detail);
    }
    char out[190];
    snprintf(out,sizeof(out),R"({"state":"ready","verified_sha256":"%s","build_id":"%s","exposed":false})",sha,build);
    return response(r,"200 OK",out);
}

bool activate_next(const RunningCapsule& running,const char *sha,const char *build) {
    if(!take())return false;
    const bool ok=!receivingNext && exposed(running.sha,running.build) &&
        reads()==running.reads && next_revision()==running.revision &&
        nextOwnerReads==running.reads && nextOwnerRevision==running.revision &&
        next.image && strcmp(next.sha,sha)==0 && strcmp(next.build,build)==0;
    if(ok){
        active=std::move(next);
        next=Capsule{};
    }
    give();
    return ok;
}
}
