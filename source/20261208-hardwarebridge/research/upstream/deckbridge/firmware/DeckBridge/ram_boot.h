#pragma once
#include <stdint.h>
#include <esp_http_server.h>
#include "boot_gate.h"
namespace ram_boot {
struct RunningCapsule {
    char sha[65];
    char build[41];
    uint32_t reads;
    uint32_t revision;
};
void capture_memory(unsigned phase);
bool init();
bool available();
bool matches_exposed(const char *sha, const char *build);
bool empty();
void arm();
void cancel(bool revoke_bootstrap=true);
void cancel_bootstrap();
bool bootstrap_ready(uint32_t link, bool eligible);
void invalidate_next();
uint32_t next_revision();
uint32_t reads();
bool expose(bool automatic=false);
bool retire(bool disconnected);
int32_t read(uint32_t lba,uint32_t offset,void* out,uint32_t size);
esp_err_t status(httpd_req_t*,const char* boot_id);
esp_err_t stage(httpd_req_t*,const char* boot_id);
esp_err_t bootstrap(httpd_req_t*,const char* boot_id,uint32_t link);
esp_err_t stage_next(httpd_req_t*,const char* boot_id,const RunningCapsule&);
bool activate_next(const RunningCapsule&,const char *sha,const char *build);
BootGate::State summary(char sha[65],char commit[41]);
const char* name(BootGate::State);
}
