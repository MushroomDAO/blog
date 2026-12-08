#include <Arduino.h>
#include <M5CoreS3.h>
#include <Preferences.h>
#include <USB.h>
#include <USBCDC.h>
#include <USBHID.h>
#include <WiFi.h>
#include <atomic>
#include <cstring>
#include <esp_https_server.h>
#include <esp_random.h>
#include <img_converters.h>
#include <tusb.h>

#include "local_config.h"
#include "perf_frame.h"
#include "gpu_frame.h"
#include "sd_reader.h"
#include "uart_capture.h"
#include "ble_status.h"
#include "ram_boot.h"

namespace {
constexpr uint32_t armDurationMs = 60000;
constexpr size_t maxJpegBytes = 512 * 1024;
constexpr uint8_t reportId = 1;
const uint8_t descriptor[] = {TUD_HID_REPORT_DESC_KEYBOARD(HID_REPORT_ID(reportId))};

class BootKeyboard : public USBHIDDevice {
 public:
  BootKeyboard() : hid(HID_ITF_PROTOCOL_KEYBOARD) {
    USBHID::addDevice(this, sizeof(descriptor));
  }

  uint16_t _onGetDescriptor(uint8_t *buffer) override {
    memcpy(buffer, descriptor, sizeof(descriptor));
    return sizeof(descriptor);
  }

  void begin() { hid.begin(); }
  bool ready() { return hid.ready(); }

  bool report(uint8_t usage) {
    const uint8_t keys[8] = {0, 0, usage};
    return hid.SendReport(reportId, keys, sizeof(keys), 100);
  }

 private:
  USBHID hid;
};

BootKeyboard keyboard;
USBCDC console;
Preferences preferences;
std::atomic<bool> usbMounted{false};
std::atomic<bool> usbSuspended{false};
std::atomic<bool> keyboardReady{false};
std::atomic<bool> cameraEnabled{false};
std::atomic<bool> wifiConnected{false};
std::atomic<bool> httpsRestartPending{false};
std::atomic<uint32_t> armUntil{0};
std::atomic<uint32_t> armEpoch{0};
std::atomic<uint32_t> safetyRevision{0};
std::atomic<uint32_t> usbLinkGeneration{0};
std::atomic<uint32_t> prebootMarker{0};
constexpr size_t maxUsbReplyHex = 1800;
constexpr size_t usbBuildIdSize = 40;
constexpr char usbReplyPrefix[] = "DLOG native:";
uint32_t usbReplyModel = 0;
portMUX_TYPE usbReplyLock = portMUX_INITIALIZER_UNLOCKED;
char usbReplyHex[maxUsbReplyHex + 1] = {};
char usbReplyBuildId[usbBuildIdSize + 1] = {};
uint32_t usbReplyLink = 0;
constexpr size_t rebootNonceSize = 16;
constexpr char rebootReadyPrefix[] = "DLOG reboot-ready:";
char usbRebootNonce[rebootNonceSize + 1] = {};
uint32_t usbReplyReads = 0;
// Experimental chat mailbox protected by the existing USB reply lock.
constexpr size_t chatTextBytes=39;
constexpr size_t chatPacketBytes=63;
enum class ChatPhase { Idle, Queued, Sent, Done, Error };
ChatPhase chatPhase=ChatPhase::Idle;
char chatReadyNonce[17]={},chatJob[17]={},chatText[chatTextBytes]={};
char chatAnswer[maxUsbReplyHex+1]={};
uint32_t chatLink=0,chatRevision=0;
bool chatBlocked=true;
PerfFrame latestPerf{};
uint32_t perfLink=0;
bool perfValid=false;
GpuFrame latestGpu{};
uint32_t gpuLink=0;
bool gpuValid=false;
bool chatBusy(){return chatPhase==ChatPhase::Queued||chatPhase==ChatPhase::Sent;}
void clearChat(){chatPhase=ChatPhase::Idle;chatReadyNonce[0]=chatJob[0]=chatText[0]=chatAnswer[0]=0;}
const char* chatPhaseName(ChatPhase p){switch(p){case ChatPhase::Idle:return "idle";case ChatPhase::Queued:return "queued";case ChatPhase::Sent:return "sent";case ChatPhase::Done:return "done";case ChatPhase::Error:return "error";}return "error";}
struct PendingReboot {
  ram_boot::RunningCapsule running;
  char nextSha[65];
  char nextBuild[41];
};
PendingReboot reboot{};
SemaphoreHandle_t actionLock;
httpd_handle_t server = nullptr;
bool cameraReady = false;
bool usbPowerSafe = false;
uint32_t sequence = 0;
uint32_t setupUntil = 0;
uint32_t touchCount = 0;
int touchX = -1;
int touchY = -1;
char bootId[17];
enum class SetupPage { Home, Networks, Password, Connecting };
SetupPage setupPage = SetupPage::Home;
int networkOffset = 0;
enum class KeyboardPage { Letters, Numbers, Symbols };
KeyboardPage keyboardPage = KeyboardPage::Letters;
bool uppercase = false;
bool showPassword = false;
size_t passwordViewOffset = 0;
String selectedSsid;
char screenPassword[65] = {};
size_t passwordLength = 0;
bool passwordRejected = false;
uint32_t connectUntil = 0;
bool sdMenu = false;
bool bootMenu = false;

bool beforeDeadline(uint32_t deadline) {
  return deadline != 0 && static_cast<int32_t>(deadline - millis()) > 0;
}

void disarm() {
  ram_boot::invalidate_next();
  armUntil.store(0);
  safetyRevision.fetch_add(1);
  portENTER_CRITICAL(&usbReplyLock);
  usbRebootNonce[0] = reboot.running.sha[0] = 0;
  clearChat();chatBlocked=true;perfValid=false;gpuValid=false;
  portEXIT_CRITICAL(&usbReplyLock);
}

void usbEvent(void *, esp_event_base_t, int32_t event, void *) {
  disarm();
  usbLinkGeneration.fetch_add(1);
  prebootMarker.store(0);
  keyboardReady.store(false);
  if (event == ARDUINO_USB_STARTED_EVENT || event == ARDUINO_USB_RESUME_EVENT) {
    usbMounted.store(true);
    usbSuspended.store(false);
  } else if (event == ARDUINO_USB_STOPPED_EVENT) {
    usbMounted.store(false);
    usbSuspended.store(false);
  } else if (event == ARDUINO_USB_SUSPEND_EVENT) {
    usbSuspended.store(true);
  }
}

esp_err_t errorResponse(httpd_req_t *request, const char *status, const char *json) {
  httpd_resp_set_status(request, status);
  httpd_resp_set_type(request, "application/json");
  return httpd_resp_sendstr(request, json);
}

bool authorize(httpd_req_t *request) {
  static constexpr char expected[] = "Bearer " DECKBRIDGE_TOKEN;
  char header[sizeof(expected)];
  if (httpd_req_get_hdr_value_len(request, "Authorization") == sizeof(expected) - 1 &&
      httpd_req_get_hdr_value_str(request, "Authorization", header, sizeof(header)) == ESP_OK) {
    unsigned difference = 0;
    for (size_t i = 0; i < sizeof(header) - 1; ++i) {
      difference |= static_cast<unsigned>(header[i] ^ expected[i]);
    }
    if (difference == 0) return true;
  }
  errorResponse(request, "401 Unauthorized", R"({"error":"unauthorized"})");
  return false;
}

const char *jsonBool(bool value) { return value ? "true" : "false"; }

esp_err_t statusHandler(httpd_req_t *request) {
  if (!authorize(request)) return ESP_OK;
  char body[850];
  snprintf(body, sizeof(body),
           R"({"firmware_version":"0.11-dev-bootstrap","protocol":"hardwarebridge-cores3-v1","boot_id":"%s","uptime_ms":%lu,"camera_ready":%s,"camera_enabled":%s,"usb_mounted":%s,"usb_suspended":%s,"hid_ready":%s,"armed":%s,"arm_epoch":"%08lx","vbus_output_disabled":%s,"ble_initialized":%s,"capabilities":{"snapshot":%s,"hid_tap":%s,"uart_read":%s,"deck_boot_stage":%s,"deck_chat":true,"deck_models":true,"deck_metrics":true,"deck_cpu_profile":true,"deck_gpu_probe":true,"deck_gpu_regs":true,"deck_gpu_memory":true,"deck_gpu_dma_probe":true,"deck_iommu_probe":true,"media_stage":false,"flash_target":false}})",
           bootId, static_cast<unsigned long>(millis()), jsonBool(cameraReady), jsonBool(cameraEnabled.load()),
           jsonBool(usbMounted.load()), jsonBool(usbSuspended.load()), jsonBool(keyboardReady.load()),
           jsonBool(beforeDeadline(armUntil.load())), static_cast<unsigned long>(armEpoch.load()), jsonBool(usbPowerSafe),
           jsonBool(ble_status::initialized()),jsonBool(cameraReady&&cameraEnabled.load()),
           jsonBool(usbPowerSafe&&keyboardReady.load()&&usbMounted.load()&&!usbSuspended.load()),
           jsonBool(uart_capture::ready()),jsonBool(ram_boot::available()&&usbPowerSafe));
  return errorResponse(request, "200 OK", body);
}

esp_err_t snapshotHandler(httpd_req_t *request) {
  if (!authorize(request)) return ESP_OK;
  if (!cameraReady || !cameraEnabled.load() || !CoreS3.Camera.get()) {
    return errorResponse(request, "503 Service Unavailable", R"({"error":"camera_unavailable"})");
  }
  uint8_t *jpeg = nullptr;
  size_t length = 0;
  if (CoreS3.Camera.fb->width <= 640 && CoreS3.Camera.fb->height <= 480) {
    frame2jpg(CoreS3.Camera.fb, 75, &jpeg, &length);
  }
  CoreS3.Camera.free();
  if (!jpeg || length == 0 || length > maxJpegBytes || !cameraEnabled.load()) {
    free(jpeg);
    return errorResponse(request, "503 Service Unavailable", R"({"error":"snapshot_unavailable"})");
  }
  char frame[16];
  snprintf(frame, sizeof(frame), "%lu", static_cast<unsigned long>(++sequence));
  httpd_resp_set_type(request, "image/jpeg");
  httpd_resp_set_hdr(request, "Cache-Control", "no-store");
  httpd_resp_set_hdr(request, "X-Frame-Sequence", frame);
  const esp_err_t result = httpd_resp_send(request, reinterpret_cast<char *>(jpeg), length);
  free(jpeg);
  return result;
}

uint8_t usageFor(const char *key) {
  if (strlen(key) == 5 && memcmp(key, "KEY_", 4) == 0 && key[4] >= '1' && key[4] <= '8') {
    return 0x1e + key[4] - '1';
  }
  const struct { const char *name; uint8_t usage; } keys[] = {
      {"ENTER", 0x28}, {"ESC", 0x29}, {"RIGHT", 0x4f}, {"LEFT", 0x50}, {"DOWN", 0x51}, {"UP", 0x52}};
  for (const auto &entry : keys) {
    if (strcmp(key, entry.name) == 0) return entry.usage;
  }
  return 0;
}

esp_err_t tapHandler(httpd_req_t *request) {
  if (!authorize(request)) return ESP_OK;
  char body[128] = {};
  if (request->content_len <= 0 || request->content_len >= sizeof(body)) {
    return errorResponse(request, "400 Bad Request", R"({"error":"invalid_request"})");
  }
  size_t read = 0;
  while (read < request->content_len) {
    const int count = httpd_req_recv(request, body + read, request->content_len - read);
    if (count <= 0) return ESP_FAIL;
    read += count;
  }
  char requestId[33], requestBoot[17], requestEpoch[9], key[9];
  int consumed = 0;
  if (sscanf(body, "%32[0-9a-f] %16[0-9a-f] %8[0-9a-f] %8[A-Z_0-9]%n",
             requestId, requestBoot, requestEpoch, key, &consumed) != 4 ||
      strlen(requestId) != 32 || strlen(requestEpoch) != 8 || static_cast<size_t>(consumed) != read || !usageFor(key)) {
    return errorResponse(request, "400 Bad Request", R"({"error":"invalid_request"})");
  }
  if (strcmp(bootId, requestBoot) || strtoul(requestEpoch, nullptr, 16) != armEpoch.load()) {
    return errorResponse(request, "409 Conflict", R"({"error":"stale_arm"})");
  }
  const uint32_t revision = safetyRevision.load();
  if (!beforeDeadline(armUntil.exchange(0))) {
    return errorResponse(request, "403 Forbidden", R"({"error":"physical_arm_required"})");
  }
  if (xSemaphoreTake(actionLock, 0) != pdTRUE) {
    return errorResponse(request, "409 Conflict", R"({"error":"busy"})");
  }
  const bool ready = revision == safetyRevision.load() && wifiConnected.load() && keyboardReady.load() &&
                     usbMounted.load() && !usbSuspended.load();
  const bool pressed = ready && keyboard.report(usageFor(key));
  const bool released = ready && keyboard.report(0);
  if (!released) keyboardReady.store(false);
  xSemaphoreGive(actionLock);
  if (!pressed || !released) {
    return errorResponse(request, "504 Gateway Timeout", R"({"error":"hid_outcome_unknown"})");
  }
  char response[116];
  snprintf(response, sizeof(response), R"({"action_id":"%s","report_sent":true,"release_sent":true})", requestId);
  return errorResponse(request, "200 OK", response);
}

esp_err_t disarmHandler(httpd_req_t *request) {
  if (!authorize(request)) return ESP_OK;
  disarm();
  ram_boot::cancel_bootstrap();
  return errorResponse(request, "200 OK", R"({"armed":false})");
}

esp_err_t uartLogHandler(httpd_req_t *request) {
  if (!authorize(request)) return ESP_OK;
  return uart_capture::respond(request,bootId);
}

esp_err_t bootStatusHandler(httpd_req_t *request){
  if(!authorize(request))return ESP_OK;
  return ram_boot::status(request,bootId);
}
esp_err_t bootStageHandler(httpd_req_t *request){
  if(!authorize(request))return ESP_OK;
  if(!usbPowerSafe||sd_reader::state()!=sd_reader::State::Off)
    return errorResponse(request,"409 Conflict",R"({"error":"media_in_use"})");
  return ram_boot::stage(request,bootId);
}

bool bootstrapMediaSafe(){
  return usbPowerSafe&&wifiConnected.load()&&usbMounted.load()&&!usbSuspended.load()&&
         sd_reader::state()==sd_reader::State::Off;
}

esp_err_t bootBootstrapHandler(httpd_req_t *request){
  if(!authorize(request))return ESP_OK;
  const uint32_t link=usbLinkGeneration.load();
  if(!bootstrapMediaSafe())
    return errorResponse(request,"409 Conflict",R"({"error":"bootstrap_media_unavailable"})");
  return ram_boot::bootstrap(request,bootId,link);
}

esp_err_t usbPrebootHandler(httpd_req_t *request) {
  if (!authorize(request)) return ESP_OK;
  const uint32_t marker = prebootMarker.load();
  if (!marker || !usbMounted.load() || usbSuspended.load()) {
    return errorResponse(request, "503 Service Unavailable", R"({"error":"no_usb_preboot_marker"})");
  }
  char body[128];
  snprintf(body, sizeof(body), R"({"boot_id":"%s","event":"model-ready","phase":"uefi","model_index":%lu})",
           bootId, static_cast<unsigned long>(marker));
  httpd_resp_set_hdr(request, "Cache-Control", "no-store");
  return errorResponse(request, "200 OK", body);
}

esp_err_t usbReplyHandler(httpd_req_t *request) {
  if (!authorize(request)) return ESP_OK;
  char hex[maxUsbReplyHex + 1];
  char buildId[usbBuildIdSize + 1];
  char rebootNonce[rebootNonceSize + 1];
  uint32_t model=0;
  const uint32_t link = usbLinkGeneration.load();
  portENTER_CRITICAL(&usbReplyLock);
  const bool available = usbReplyLink == link && usbReplyHex[0];
  if (available) {
    memcpy(hex, usbReplyHex, sizeof(hex));
    memcpy(buildId, usbReplyBuildId, sizeof(buildId));
    memcpy(rebootNonce, usbRebootNonce, sizeof(rebootNonce));
    model=usbReplyModel;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  if (!available || usbLinkGeneration.load() != link || !usbMounted.load() || usbSuspended.load()) {
    return errorResponse(request, "503 Service Unavailable", R"({"error":"no_native_usb_reply"})");
  }
  char body[maxUsbReplyHex + 270];
  snprintf(body, sizeof(body), R"({"boot_id":"%s","event":"model-reply","phase":"native","model_index":%lu,"build_id":"%s","usb_link":%lu,"reboot_nonce":"%s","reply_hex":"%s"})",
           bootId, static_cast<unsigned long>(model), buildId, static_cast<unsigned long>(link), rebootNonce, hex);
  httpd_resp_set_hdr(request, "Cache-Control", "no-store");
  return errorResponse(request, "200 OK", body);
}

template<size_t N>
bool readHeader(httpd_req_t *request, const char *key, char (&out)[N]) {
  return httpd_req_get_hdr_value_len(request, key) == N - 1 &&
         httpd_req_get_hdr_value_str(request, key, out, N) == ESP_OK;
}

bool currentRebootProof(httpd_req_t *request, PendingReboot &pending, uint32_t &link,
                        char (&nonce)[rebootNonceSize + 1]) {
  char boot[17], linkHeader[9], expectedLink[9];
  link = usbLinkGeneration.load();
  snprintf(expectedLink, sizeof(expectedLink), "%08lx", static_cast<unsigned long>(link));
  if (!readHeader(request, "X-Boot-Id", boot) || strcmp(boot, bootId) ||
      !readHeader(request, "X-USB-Link", linkHeader) || strcmp(linkHeader, expectedLink) ||
      !readHeader(request, "X-Reboot-Nonce", nonce) ||
      !readHeader(request, "X-Active-SHA256", pending.running.sha)) return false;

  portENTER_CRITICAL(&usbReplyLock);
  const bool ready = usbReplyLink == link && usbLinkGeneration.load() == link &&
                     usbMounted.load() && !usbSuspended.load() && usbRebootNonce[0] &&
                     strcmp(nonce, usbRebootNonce) == 0 && !reboot.running.sha[0] && !chatBusy();
  memcpy(pending.running.build, usbReplyBuildId, sizeof(pending.running.build));
  pending.running.reads = usbReplyReads;
  pending.running.revision = ram_boot::next_revision();
  portEXIT_CRITICAL(&usbReplyLock);
  return ready && sd_reader::virtual_present() &&
         ram_boot::matches_exposed(pending.running.sha, pending.running.build);
}

esp_err_t stageNextHandler(httpd_req_t *request) {
  if (!authorize(request)) return ESP_OK;
  PendingReboot pending{};
  uint32_t link;
  char nonce[rebootNonceSize + 1];
  if (!currentRebootProof(request, pending, link, nonce))
    return errorResponse(request, "409 Conflict", R"({"error":"invalid_reboot_session"})");
  return ram_boot::stage_next(request, bootId, pending.running);
}

esp_err_t queueReboot(httpd_req_t *request, bool activateNext) {
  if (!authorize(request)) return ESP_OK;
  PendingReboot pending{};
  uint32_t link;
  char nonce[rebootNonceSize + 1];
  if (request->content_len ||
      (activateNext && (!readHeader(request, "X-Next-SHA256", pending.nextSha) ||
                        !readHeader(request, "X-Next-Build-Id", pending.nextBuild))) ||
      !currentRebootProof(request, pending, link, nonce))
    return errorResponse(request, "409 Conflict", R"({"error":"invalid_reboot_session"})");

  portENTER_CRITICAL(&usbReplyLock);
  const bool ready = usbReplyLink == link && usbLinkGeneration.load() == link &&
                     pending.running.revision == ram_boot::next_revision() &&
                     strcmp(nonce, usbRebootNonce) == 0 && !reboot.running.sha[0] && !chatBusy();
  if (ready) reboot = pending;
  portEXIT_CRITICAL(&usbReplyLock);
  if (!ready) return errorResponse(request, "409 Conflict", R"({"error":"reboot_not_armed"})");
  return errorResponse(request, "202 Accepted", R"({"queued":true,"deck_reboot_verified":false})");
}

esp_err_t bootRebootHandler(httpd_req_t *request) { return queueReboot(request, false); }
esp_err_t activateNextHandler(httpd_req_t *request) { return queueReboot(request, true); }

esp_err_t chatStatusHandler(httpd_req_t *request) {
  if(!authorize(request))return ESP_OK;
  const uint32_t link=usbLinkGeneration.load();
  char ready[17]={},job[17]={},answer[maxUsbReplyHex+1]={},build[41]={};
  ChatPhase phase=ChatPhase::Idle;
  uint32_t model=0;
  portENTER_CRITICAL(&usbReplyLock);
  if(!chatBlocked&&usbReplyLink==link&&usbMounted.load()&&!usbSuspended.load()){
    memcpy(ready,chatReadyNonce,sizeof(ready));memcpy(job,chatJob,sizeof(job));
    memcpy(answer,chatAnswer,sizeof(answer));memcpy(build,usbReplyBuildId,sizeof(build));
    phase=chatPhase;model=usbReplyModel;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  if(usbLinkGeneration.load()!=link||!build[0])
    return errorResponse(request,"503 Service Unavailable",R"({"error":"no_chat_session"})");
  char body[maxUsbReplyHex+240];
  snprintf(body,sizeof(body),R"({"boot_id":"%s","usb_link":%lu,"build_id":"%s","model_index":%lu,"ready_nonce":"%s","request_id":"%s","state":"%s","reply_hex":"%s"})",
    bootId,static_cast<unsigned long>(link),build,static_cast<unsigned long>(model),ready,job,chatPhaseName(phase),answer);
  httpd_resp_set_hdr(request,"Cache-Control","no-store");
  return errorResponse(request,"200 OK",body);
}

esp_err_t chatAskHandler(httpd_req_t *request){
  if(!authorize(request))return ESP_OK;
  PendingReboot proof{};uint32_t link;char nonce[17],text[chatTextBytes]={};
  if(request->content_len<1||request->content_len>=chatTextBytes||
     !currentRebootProof(request,proof,link,nonce))
    return errorResponse(request,"409 Conflict",R"({"error":"chat_not_ready"})");
  size_t received=0;bool nonblank=false;
  while(received<request->content_len){
    int n=httpd_req_recv(request,text+received,request->content_len-received);
    if(n<=0)return ESP_FAIL;
    received+=static_cast<size_t>(n);
  }
  for(size_t i=0;i<received;i++){
    if(text[i]<32||text[i]>126)return errorResponse(request,"400 Bad Request",R"({"error":"printable_ascii_required"})");
    nonblank|=text[i]!=' ';
  }
  if(!nonblank)return errorResponse(request,"400 Bad Request",R"({"error":"empty_prompt"})");
  portENTER_CRITICAL(&usbReplyLock);
  const bool ready=!chatBlocked&&!chatBusy()&&!reboot.running.sha[0]&&
    usbReplyLink==link&&usbLinkGeneration.load()==link&&wifiConnected.load()&&
    usbMounted.load()&&!usbSuspended.load()&&
    proof.running.revision==ram_boot::next_revision()&&
    !strcmp(nonce,chatReadyNonce)&&!strcmp(nonce,usbRebootNonce);
  if(ready){
    memcpy(chatJob,nonce,sizeof(chatJob));memcpy(chatText,text,sizeof(chatText));
    chatAnswer[0]=chatReadyNonce[0]=usbRebootNonce[0]=0;
    chatLink=link;chatRevision=safetyRevision.load();chatPhase=ChatPhase::Queued;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  if(!ready)return errorResponse(request,"409 Conflict",R"({"error":"chat_session_changed"})");
  ram_boot::invalidate_next();
  char body[128];snprintf(body,sizeof(body),R"({"queued":true,"request_id":"%s","inference_verified":false})",nonce);
  return errorResponse(request,"202 Accepted",body);
}

esp_err_t metricsHandler(httpd_req_t* request){
  if(!authorize(request))return ESP_OK;
  PerfFrame perf{};char build[41]={};
  uint32_t model=0;const uint32_t link=usbLinkGeneration.load();
  portENTER_CRITICAL(&usbReplyLock);
  const bool valid=perfValid&&perfLink==link&&usbReplyLink==link&&
    usbMounted.load()&&!usbSuspended.load();
  if(valid){perf=latestPerf;model=usbReplyModel;memcpy(build,usbReplyBuildId,41);}
  portEXIT_CRITICAL(&usbReplyLock);
  if(!valid||link!=usbLinkGeneration.load())
    return errorResponse(request,"503 Service Unavailable",R"({"error":"no_metrics"})");
  char body[520];
  snprintf(body,sizeof(body),R"({"boot_id":"%s","usb_link":%lu,"build_id":"%s","model_index":%lu,"request_id":"%s","prompt_tokens":%llu,"generated_tokens":%llu,"prefill_ns":%llu,"decode_ns":%llu,"cores":%llu,"context_limit":%llu,"q4_f16c_enabled":%s})",
    bootId,static_cast<unsigned long>(link),build,static_cast<unsigned long>(model),perf.nonce,
    (unsigned long long)perf.values[0],(unsigned long long)perf.values[1],
    (unsigned long long)perf.values[2],(unsigned long long)perf.values[3],
    (unsigned long long)perf.values[4],(unsigned long long)perf.values[5],
    perf.hasQ4Mode ? jsonBool(perf.values[6]!=0) : "null");
  httpd_resp_set_hdr(request,"Cache-Control","no-store");
  return errorResponse(request,"200 OK",body);
}

esp_err_t gpuHandler(httpd_req_t* request){
  if(!authorize(request))return ESP_OK;
  GpuFrame report{};char build[41]={};
  uint32_t model=0;const uint32_t link=usbLinkGeneration.load();
  portENTER_CRITICAL(&usbReplyLock);
  const bool valid=gpuValid&&gpuLink==link&&usbReplyLink==link&&
    usbMounted.load()&&!usbSuspended.load();
  if(valid){report=latestGpu;model=usbReplyModel;memcpy(build,usbReplyBuildId,41);}
  portEXIT_CRITICAL(&usbReplyLock);
  if(!valid||link!=usbLinkGeneration.load())
    return errorResponse(request,"503 Service Unavailable",R"({"error":"no_gpu_report"})");
  char body[864];
  snprintf(body,sizeof(body),R"({"boot_id":"%s","usb_link":%lu,"build_id":"%s","model_index":%lu,"gpu_hex":"%s","compute_ready":false})",
    bootId,static_cast<unsigned long>(link),build,static_cast<unsigned long>(model),report.hex);
  httpd_resp_set_hdr(request,"Cache-Control","no-store");
  return errorResponse(request,"200 OK",body);
}

void startServer() {
  httpd_ssl_config_t config = HTTPD_SSL_CONFIG_DEFAULT();
  config.servercert = reinterpret_cast<const uint8_t *>(deckbridgeCertificate);
  config.servercert_len = sizeof(deckbridgeCertificate);
  config.prvtkey_pem = reinterpret_cast<const uint8_t *>(deckbridgePrivateKey);
  config.prvtkey_len = sizeof(deckbridgePrivateKey);
  config.httpd.max_open_sockets = 2;
  config.httpd.max_uri_handlers = 17;
  config.httpd.lru_purge_enable = true;
  config.httpd.recv_wait_timeout = 3;
  config.httpd.send_wait_timeout = 3;
  config.httpd.stack_size = 12288;
  if (httpd_ssl_start(&server, &config) != ESP_OK) return;
  const httpd_uri_t routes[] = {
      {.uri = "/v1/status", .method = HTTP_GET, .handler = statusHandler},
      {.uri = "/v1/snapshot", .method = HTTP_GET, .handler = snapshotHandler},
      {.uri = "/v1/hid/tap", .method = HTTP_POST, .handler = tapHandler},
      {.uri = "/v1/hid/disarm", .method = HTTP_POST, .handler = disarmHandler},
      {.uri = "/v1/usb/preboot", .method = HTTP_GET, .handler = usbPrebootHandler},
      {.uri = "/v1/usb/reply", .method = HTTP_GET, .handler = usbReplyHandler},
      {.uri = "/v1/chat/status", .method = HTTP_GET, .handler = chatStatusHandler},
      {.uri = "/v1/usb/metrics", .method = HTTP_GET, .handler = metricsHandler},
      {.uri = "/v1/usb/gpu", .method = HTTP_GET, .handler = gpuHandler},
      {.uri = "/v1/chat/ask", .method = HTTP_POST, .handler = chatAskHandler},
      {.uri = "/v1/uart/log", .method = HTTP_GET, .handler = uartLogHandler},
      {.uri = "/v1/boot/status", .method = HTTP_GET, .handler = bootStatusHandler},
      {.uri = "/v1/boot/reboot", .method = HTTP_POST, .handler = bootRebootHandler},
      {.uri = "/v1/boot/next/stage", .method = HTTP_PUT, .handler = stageNextHandler},
      {.uri = "/v1/boot/next/activate", .method = HTTP_POST, .handler = activateNextHandler},
      {.uri = "/v1/boot/stage", .method = HTTP_PUT, .handler = bootStageHandler},
      {.uri = "/v1/boot/bootstrap", .method = HTTP_PUT, .handler = bootBootstrapHandler}};
  for (const auto &route : routes) {
    if (httpd_register_uri_handler(server, &route) != ESP_OK) {
      httpd_ssl_stop(server);
      server = nullptr;
      return;
    }
  }
}

void handleWifiDisconnect() {
  httpsRestartPending.store(true);
  disarm();
  uart_capture::stop();
  ram_boot::cancel(false);
}

// Wi-Fi events run on a different task. Release invalidated sockets from the
// main loop, where the server handle is owned, without touching USB.
void serviceHttps(bool connected) {
  static uint32_t retryAt = 0;
  if (beforeDeadline(retryAt)) return;
  if (httpsRestartPending.exchange(false) && server) {
    if (httpd_ssl_stop(server) != ESP_OK) {
      httpsRestartPending.store(true);
      retryAt = millis() + 5000;
      return;
    }
    server = nullptr;
  }
  if (connected && !server && WiFi.localIP() != IPAddress()) {
    startServer();
    retryAt = millis() + 5000;
  }
}

int hexDigit(char digit) {
  if (digit >= '0' && digit <= '9') return digit - '0';
  if (digit >= 'a' && digit <= 'f') return digit - 'a' + 10;
  return -1;
}

bool decodeHex(const char *input, char *output, size_t capacity) {
  const size_t length = strlen(input);
  if (length % 2 || length / 2 >= capacity) return false;
  for (size_t i = 0; i < length; i += 2) {
    const int hi = hexDigit(input[i]), lo = hexDigit(input[i + 1]);
    if (hi < 0 || lo < 0 || (hi == 0 && lo == 0)) return false;
    output[i / 2] = (hi << 4) | lo;
  }
  output[length / 2] = '\0';
  return true;
}

bool deckUsbLogsAvailable() {
  const auto media = sd_reader::state();
  return usbMounted.load() && !usbSuspended.load() &&
         (media == sd_reader::State::Off || media == sd_reader::State::Virtual);
}

bool acceptUsbReply(const char *line, size_t length, uint32_t link) {
  constexpr size_t prefixLength = sizeof(usbReplyPrefix) - 1;
  if (length <= prefixLength+2 || memcmp(line, usbReplyPrefix, prefixLength) != 0 ||
      line[prefixLength]<'1'||line[prefixLength]>'4'||line[prefixLength+1]!=':') return false;
  const uint32_t model=line[prefixLength]-'0';
  const char *hex = line + prefixLength+2;
  size_t hexLength = length - prefixLength-2;
  char buildId[usbBuildIdSize + 1] = {};
  if (hexLength > usbBuildIdSize && hex[usbBuildIdSize] == ':') {
    for (size_t i = 0; i < usbBuildIdSize; ++i) {
      if (hexDigit(hex[i]) < 0) return false;
    }
    memcpy(buildId, hex, usbBuildIdSize);
    hex += usbBuildIdSize + 1;
    hexLength -= usbBuildIdSize + 1;
  }
  if (!hexLength || hexLength > maxUsbReplyHex || hexLength % 2 || !deckUsbLogsAvailable()) return false;
  for (size_t i = 0; i < hexLength; ++i) {
    if (hexDigit(hex[i]) < 0) return false;
  }
  portENTER_CRITICAL(&usbReplyLock);
  memcpy(usbReplyHex, hex, hexLength + 1);
  memcpy(usbReplyBuildId, buildId, sizeof(buildId));
  usbReplyLink = link;
  usbReplyModel = model;
  usbReplyReads = ram_boot::reads();
  clearChat();chatBlocked=false;perfValid=false;gpuValid=false;
  usbRebootNonce[0] = reboot.running.sha[0] = 0;
  portEXIT_CRITICAL(&usbReplyLock);
  return true;
}

bool acceptRebootReady(const char *line, size_t length, uint32_t link) {
  constexpr size_t prefixLength = sizeof(rebootReadyPrefix) - 1;
  if (length != prefixLength + rebootNonceSize || memcmp(line, rebootReadyPrefix, prefixLength) ||
      !deckUsbLogsAvailable()) return false;
  const char *nonce = line + prefixLength;
  for (size_t i = 0; i < rebootNonceSize; ++i) {
    if (hexDigit(nonce[i]) < 0) return false;
  }
  portENTER_CRITICAL(&usbReplyLock);
  if (usbReplyLink == link && usbReplyBuildId[0] && !reboot.running.sha[0] && !chatBusy()) {
    memcpy(usbRebootNonce, nonce, sizeof(usbRebootNonce));chatReadyNonce[0]=0;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  return true;
}

bool acceptChatReady(const char* line,size_t length,uint32_t link){
  constexpr char prefix[]="DLOG chat-ready:";
  constexpr size_t n=sizeof(prefix)-1;
  if(length!=n+16||memcmp(line,prefix,n)||!deckUsbLogsAvailable())return false;
  const char* nonce=line+n;
  for(size_t i=0;i<16;i++)if(hexDigit(nonce[i])<0)return false;
  portENTER_CRITICAL(&usbReplyLock);
  if(!chatBlocked&&!chatBusy()&&usbReplyLink==link&&usbLinkGeneration.load()==link&&
     usbReplyBuildId[0]&&!reboot.running.sha[0]&&strcmp(nonce,chatJob)){
    memcpy(chatReadyNonce,nonce,17);memcpy(usbRebootNonce,nonce,17);
  }
  portEXIT_CRITICAL(&usbReplyLock);
  return true;
}
bool acceptChatResult(const char* line,size_t length,uint32_t link){
  constexpr char good[]="DLOG chat:",bad[]="DLOG chat-error:";
  bool error=length==sizeof(bad)-1+16&&!memcmp(line,bad,sizeof(bad)-1);
  size_t n=error?sizeof(bad)-1:sizeof(good)-1;
  if(!error&&(length<=n+17||memcmp(line,good,n)||line[n+16]!=':'))return false;
  const char* nonce=line+n;
  for(size_t i=0;i<16;i++)if(hexDigit(nonce[i])<0)return false;
  const char* hex=error?"":nonce+17;
  size_t len=error?0:length-n-17;
  if(!error&&(!len||len>maxUsbReplyHex||len%2))return false;
  for(size_t i=0;i<len;i++)if(hexDigit(hex[i])<0)return false;
  if(!deckUsbLogsAvailable())return false;
  portENTER_CRITICAL(&usbReplyLock);
  if(!chatBlocked&&chatPhase==ChatPhase::Sent&&chatLink==link&&
     usbLinkGeneration.load()==link&&!memcmp(chatJob,nonce,16)){
    memcpy(chatAnswer,hex,len);chatAnswer[len]=0;
    chatPhase=error?ChatPhase::Error:ChatPhase::Done;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  return true;
}
bool acceptGpu(const char* line,size_t length,uint32_t link){
  GpuFrame sample{};
  if(!parseGpuFrame(line,length,sample)||!deckUsbLogsAvailable())return false;
  portENTER_CRITICAL(&usbReplyLock);
  if(!chatBlocked&&usbReplyLink==link&&usbLinkGeneration.load()==link&&
     usbReplyBuildId[0]&&!chatJob[0]){
    latestGpu=sample;gpuLink=link;gpuValid=true;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  return true;
}
bool acceptMetrics(const char* line,size_t length,uint32_t link){
  PerfFrame sample{};
  if(!parsePerfFrame(line,length,sample)||!deckUsbLogsAvailable())return false;
  portENTER_CRITICAL(&usbReplyLock);
  const bool bootSample=!strcmp(sample.nonce,"0000000000000000")&&!chatJob[0];
  const bool chatSample=chatPhase==ChatPhase::Done&&chatLink==link&&!strcmp(sample.nonce,chatJob);
  if(!chatBlocked&&usbReplyLink==link&&usbLinkGeneration.load()==link&&usbReplyBuildId[0]&&
      (bootSample||chatSample)){
    latestPerf=sample;perfLink=link;perfValid=true;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  return true;
}
void sendPendingChat(){
  if(console.availableForWrite()<chatPacketBytes||!sd_reader::virtual_present())return;
  char packet[chatPacketBytes]={};uint32_t link=usbLinkGeneration.load(),revision=0;
  bool send=false;
  portENTER_CRITICAL(&usbReplyLock);
  if(!chatBlocked&&chatPhase==ChatPhase::Queued&&chatLink==link&&
     chatRevision==safetyRevision.load()&&usbMounted.load()&&!usbSuspended.load()&&wifiConnected.load()){
    memcpy(packet,"DBPROMPT",8);memcpy(packet+8,chatJob,16);memcpy(packet+24,chatText,chatTextBytes);
    chatText[0]=0;revision=chatRevision;chatPhase=ChatPhase::Sent;send=true;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  if(!send)return;
  if(link!=usbLinkGeneration.load()||revision!=safetyRevision.load())return;
  if(console.write(reinterpret_cast<uint8_t*>(packet),sizeof(packet))!=sizeof(packet)){
    portENTER_CRITICAL(&usbReplyLock);
    if(chatPhase==ChatPhase::Sent&&chatLink==link)chatPhase=ChatPhase::Error;
    portEXIT_CRITICAL(&usbReplyLock);
  }
}

void sendPendingReboot() {
  char message[8 + rebootNonceSize + 1] = "DBREBOOT";
  if (console.availableForWrite() < sizeof(message) - 1 || !sd_reader::virtual_present()) return;
  const uint32_t link = usbLinkGeneration.load();

  PendingReboot pending{};
  portENTER_CRITICAL(&usbReplyLock);
  if (reboot.running.sha[0] && usbReplyLink == link && usbMounted.load() &&
      !usbSuspended.load() && reboot.running.revision == ram_boot::next_revision()) {
    pending = reboot;
    memcpy(message + 8, usbRebootNonce, rebootNonceSize);
    usbRebootNonce[0] = reboot.running.sha[0] = 0;
    chatReadyNonce[0]=0;chatBlocked=true;
  }
  portEXIT_CRITICAL(&usbReplyLock);
  if (!pending.running.sha[0]) return;

  const bool exposed = pending.nextSha[0]
      ? ram_boot::activate_next(pending.running, pending.nextSha, pending.nextBuild)
      : ram_boot::matches_exposed(pending.running.sha, pending.running.build);
  if (exposed && link == usbLinkGeneration.load() &&
      pending.running.revision == ram_boot::next_revision()) {
    console.write(reinterpret_cast<uint8_t *>(message), sizeof(message) - 1);
  }
}

// Provisioning requires local SETUP. USB log messages only update read-only evidence.
void processConsole() {
  static char line[sizeof(usbReplyPrefix) + 2 + usbBuildIdSize + 1 + maxUsbReplyHex];
  static size_t length = 0;
  static bool overflow = false;
  static uint32_t observedLink = 0;
  const uint32_t link = usbLinkGeneration.load();
  if (link != observedLink) {
    explicit_bzero(line, sizeof(line));
    length = 0;
    overflow = false;
    observedLink = link;
  }
  for (int count = 0; count < 256 && console.available(); ++count) {
    const char ch = console.read();
    if (ch != '\n') {
      if (length < sizeof(line) - 1) line[length++] = ch;
      else overflow = true;
      continue;
    }
    line[length] = '\0';
    static constexpr char prefix[] = "DLOG preboot:model-ready=";
    constexpr size_t prefixLength = sizeof(prefix) - 1;
    if (!overflow && length == prefixLength + 1 && memcmp(line, prefix, prefixLength) == 0 &&
        line[prefixLength] >= '1' && line[prefixLength] <= '8' && deckUsbLogsAvailable()) {
      prebootMarker.store(line[prefixLength] - '0');
      if (usbLinkGeneration.load() != link) prebootMarker.store(0);
    } else if (!overflow && acceptUsbReply(line, length, link)) {
      // The host reads the received text through the authenticated HTTPS API.
    } else if (!overflow && (acceptGpu(line,length,link)||acceptMetrics(line,length,link)||acceptChatResult(line,length,link)||acceptChatReady(line,length,link))) {
      // Request-bound remote model result or next idle proof.
    } else if (!overflow && acceptRebootReady(line, length, link)) {
      // A matching authenticated request is still required to send the nonce back.
    } else if (!overflow && strcmp(line, "status") == 0) {
      console.printf("deckbridge/0.1 camera=%d camera_enabled=%d usb=%d vbus_off=%d https=%d setup=%d touch_count=%lu touch=%d,%d lcd=%dx%d sd=%s sd_bytes=%llu ip=%s\n",
                     cameraReady, cameraEnabled.load(), usbMounted.load(), usbPowerSafe, server != nullptr,
                     beforeDeadline(setupUntil), static_cast<unsigned long>(touchCount), touchX, touchY,
                     CoreS3.Display.width(), CoreS3.Display.height(),
                     sd_reader::status(), static_cast<unsigned long long>(sd_reader::capacity()),
                     WiFi.localIP().toString().c_str());
    } else if (!overflow && beforeDeadline(setupUntil) && strncmp(line, "wifi ", 5) == 0) {
      char *separator = strchr(line + 5, ' ');
      char ssid[33], password[65];
      if (separator) *separator = '\0';
      if (separator && decodeHex(line + 5, ssid, sizeof(ssid)) && ssid[0] &&
          decodeHex(separator + 1, password, sizeof(password)) && strlen(password) >= 8 &&
          preferences.putString("ssid", ssid) && preferences.putString("password", password)) {
        setupUntil = 0;
        setupPage = SetupPage::Home;
        explicit_bzero(screenPassword, sizeof(screenPassword));
        passwordLength = 0;
        disarm();
        WiFi.begin(ssid, password);
        console.println("wifi saved");
      } else {
        console.println("wifi rejected");
      }
      explicit_bzero(password, sizeof(password));
    } else {
      console.println("command rejected");
    }
    explicit_bzero(line, sizeof(line));
    length = 0;
    overflow = false;
  }
}

constexpr int buttonRowHeight = 50;
constexpr int networkRows = 5;
constexpr int networkTop = 40;
constexpr int networkRowHeight = 27;
constexpr int keyboardTop = 66;
constexpr int keyboardRowHeight = 30;
constexpr int passwordTop = 28;
constexpr int passwordHeight = 33;
constexpr size_t visiblePasswordCharacters = 16;

const char *keyboardCharacters() {
  switch (keyboardPage) {
    case KeyboardPage::Letters: return uppercase ? "QWERTYUIOPASDFGHJKLZXCVBNM" : "qwertyuiopasdfghjklzxcvbnm";
    case KeyboardPage::Numbers: return "1234567890";
    case KeyboardPage::Symbols: return "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~";
  }
  return "";
}

int keyboardColumns() {
  switch (keyboardPage) {
    case KeyboardPage::Letters: return 7;
    case KeyboardPage::Numbers: return 5;
    case KeyboardPage::Symbols: return 8;
  }
  return 7;
}

void startWifiSetup() {
  disarm();
  setupUntil = millis() + 60000;
  setupPage = SetupPage::Networks;
  networkOffset = 0;
  WiFi.scanDelete();
  WiFi.scanNetworks(true);
}

void drawButton(int x, int y, int width, const char *label, uint32_t border, uint32_t background) {
  auto &screen = CoreS3.Display;
  screen.fillRect(x, y, width, buttonRowHeight, background);
  screen.drawRect(x, y, width, buttonRowHeight, border);
  screen.drawString(label, x + width / 2, y + buttonRowHeight / 2);
}

void drawSetup() {
  auto &screen = CoreS3.Display;
  const int width = screen.width();
  const int controls = screen.height() - buttonRowHeight;
  screen.fillScreen(TFT_BLACK);
  screen.setTextSize(2);
  screen.setTextDatum(top_left);
  screen.setCursor(8, 8);
  if (setupPage == SetupPage::Networks) {
    screen.println("Wi-Fi networks");
    const int count = WiFi.scanComplete();
    if (count <= 0) {
      screen.setCursor(8, networkTop);
      screen.println(count == WIFI_SCAN_RUNNING ? "Scanning..." : "No networks found");
    }
    for (int row = 0; row < networkRows && row + networkOffset < count; ++row) {
      screen.setCursor(8, networkTop + row * networkRowHeight);
      const String ssid = WiFi.SSID(row + networkOffset);
      screen.printf("%.22s\n", ssid.c_str());
    }
    screen.setCursor(8, controls - 16);
    screen.setTextSize(1);
    if (beforeDeadline(setupUntil)) {
      screen.printf("USB setup: %lu s", static_cast<unsigned long>((setupUntil - millis() + 999) / 1000));
    }
    screen.setTextSize(2);
    screen.setTextDatum(middle_center);
    const int col = width / 4;
    const char *labels[] = {"BACK", "PREV", "NEXT", "SCAN"};
    for (int index = 0; index < 4; ++index) {
      drawButton(index * col, controls, col, labels[index], TFT_WHITE, TFT_BLACK);
    }
    return;
  }
  screen.printf("%.23s\n", selectedSsid.c_str());
  if (setupPage == SetupPage::Connecting) {
    screen.println("Connecting...");
    return;
  }
  if (passwordRejected) {
    screen.setTextSize(1);
    screen.drawString("Check password / Wi-Fi", 8, 54);
    screen.setTextSize(2);
  }
  const int visibilityX = width - 80;
  screen.drawRect(visibilityX, passwordTop, 80, passwordHeight, TFT_WHITE);
  screen.setCursor(8, passwordTop + 5);
  if (showPassword && passwordLength) {
    const size_t offset = std::min(passwordViewOffset, passwordLength - 1);
    screen.printf("%s%.*s", offset ? "..." : "", static_cast<int>(visiblePasswordCharacters), screenPassword + offset);
  } else {
    screen.printf("Password: %u chars", static_cast<unsigned>(passwordLength));
  }
  screen.setTextDatum(middle_center);
  screen.drawString(showPassword ? "HIDE" : "SHOW", visibilityX + 40, passwordTop + passwordHeight / 2);
  const int columns = keyboardColumns();
  const char *characters = keyboardCharacters();
  const int count = strlen(characters);
  const bool hasExtraKey = keyboardPage != KeyboardPage::Symbols;
  for (int index = 0; index < count + hasExtraKey; ++index) {
    const int column = index % columns;
    const int x = (column * width + columns - 1) / columns;
    const int right = ((column + 1) * width + columns - 1) / columns;
    const int y = keyboardTop + (index / columns) * keyboardRowHeight;
    const char key[] = {characters[index], '\0'};
    const char *label = index < count ? key : (keyboardPage == KeyboardPage::Letters ? "Aa" : "#+=");
    screen.drawRect(x, y, right - x, keyboardRowHeight, TFT_WHITE);
    screen.drawString(label, (x + right) / 2, y + keyboardRowHeight / 2);
  }
  const int col = width / 5;
  const char *labels[] = {"BACK", keyboardPage == KeyboardPage::Letters ? "123" : "ABC", "SPACE", "DEL", "JOIN"};
  for (int index = 0; index < 5; ++index) {
    drawButton(index * col, controls, col, labels[index], TFT_WHITE, index == 4 ? TFT_DARKGREEN : TFT_BLACK);
  }
}

void setupTouch(int x, int y) {
  const auto &screen = CoreS3.Display;
  if (x < 0 || x >= screen.width() || y < 0 || y >= screen.height()) return;
  const int controls = screen.height() - buttonRowHeight;
  if (setupPage == SetupPage::Networks) {
    const int count = WiFi.scanComplete();
    if (y >= controls) {
      switch (x * 4 / screen.width()) {
        case 0: setupPage = SetupPage::Home; setupUntil = 0; WiFi.scanDelete(); break;
        case 1: networkOffset = std::max(0, networkOffset - networkRows); break;
        case 2: if (networkOffset + networkRows < count) networkOffset += networkRows; break;
        case 3: if (count != WIFI_SCAN_RUNNING) startWifiSetup(); break;
      }
    } else if (y >= networkTop && y < networkTop + networkRows * networkRowHeight) {
      const int index = networkOffset + (y - networkTop) / networkRowHeight;
      if (index >= count || index >= 256) return;
      selectedSsid = WiFi.SSID(index);
      if (selectedSsid.isEmpty()) return;
      keyboardPage = KeyboardPage::Letters;
      uppercase = false;
      showPassword = false;
      passwordRejected = false;
      setupPage = SetupPage::Password;
    }
    return;
  }
  if (setupPage != SetupPage::Password) return;
  if (y >= passwordTop && y < passwordTop + passwordHeight) {
    if (x >= screen.width() - 80) {
      showPassword = !showPassword;
      passwordViewOffset = 0;
    } else if (showPassword && passwordLength > visiblePasswordCharacters) {
      passwordViewOffset += visiblePasswordCharacters;
      if (passwordViewOffset >= passwordLength) passwordViewOffset = 0;
    }
    return;
  }
  char character = '\0';
  if (y >= controls) {
    switch (x * 5 / screen.width()) {
      case 0:
        explicit_bzero(screenPassword, sizeof(screenPassword));
        passwordLength = 0;
        showPassword = false;
        setupPage = SetupPage::Networks;
        return;
      case 1:
        keyboardPage = keyboardPage == KeyboardPage::Letters ? KeyboardPage::Numbers : KeyboardPage::Letters;
        return;
      case 2: character = ' '; break;
      case 3: if (passwordLength) screenPassword[--passwordLength] = '\0'; return;
      case 4:
        if (passwordLength < 8) { passwordRejected = true; return; }
        showPassword = false;
        WiFi.disconnect();
        WiFi.begin(selectedSsid.c_str(), screenPassword);
        connectUntil = millis() + 20000;
        setupPage = SetupPage::Connecting;
        return;
    }
  } else if (y >= keyboardTop && y < keyboardTop + 4 * keyboardRowHeight) {
    const int columns = keyboardColumns();
    const size_t index = (y - keyboardTop) / keyboardRowHeight * columns + x * columns / screen.width();
    const char *characters = keyboardCharacters();
    const size_t count = strlen(characters);
    if (index < count) {
      character = characters[index];
    } else if (index == count && keyboardPage == KeyboardPage::Letters) {
      uppercase = !uppercase;
    } else if (index == count && keyboardPage == KeyboardPage::Numbers) {
      keyboardPage = KeyboardPage::Symbols;
    }
  }
  if (character && passwordLength < sizeof(screenPassword) - 1) {
    screenPassword[passwordLength++] = character;
    passwordViewOffset = passwordLength > visiblePasswordCharacters ? passwordLength - visiblePasswordCharacters : 0;
  }
}

void drawScreen() {
  if (setupPage != SetupPage::Home) { drawSetup(); return; }
  auto &screen = CoreS3.Display;
  screen.fillScreen(TFT_BLACK);
  screen.setTextSize(2);
  if(bootMenu){
    char sha[65],commit[41];auto state=ram_boot::summary(sha,commit);
    screen.setCursor(8,8);screen.println("Deck USB boot");
    screen.printf("State: %s\n",ram_boot::name(state));
    if(*sha)screen.printf("SHA %.16s\n",sha);
    if(*commit)screen.printf("Build %.12s\n",commit);
    screen.setTextSize(1);
    screen.println("Volatile: re-upload after CoreS3 power loss.");
    screen.println("EXPOSE/HIDE only when Deck storage is idle.");
    screen.println("Compare SHA. Do not interrupt boot reads.");
    screen.setTextSize(2);screen.setTextDatum(middle_center);
    int w=screen.width()/3,y=screen.height()-buttonRowHeight;
    drawButton(0,y,w,"BACK",TFT_WHITE,TFT_BLACK);
    const char* left=state==BootGate::Empty?"ARM":state==BootGate::Exposed?"HIDE":"CANCEL";
    drawButton(w,y,w,left,TFT_WHITE,TFT_BLACK);
    drawButton(2*w,y,screen.width()-2*w,state==BootGate::Ready?"EXPOSE":"--",TFT_WHITE,TFT_BLACK);
    screen.setTextDatum(top_left);return;
  }
  if (sdMenu) {
    screen.setCursor(8, 10);
    screen.println("USB microSD reader");
    screen.println("Choose access level.");
    screen.println("Eject in Windows first.");
    const int width = screen.width() / 3;
    const int y = screen.height() - buttonRowHeight;
    screen.setTextDatum(middle_center);
    drawButton(0, y, width, "BACK", TFT_WHITE, TFT_BLACK);
    drawButton(width, y, width, "READ", TFT_WHITE, TFT_BLACK);
    drawButton(width * 2, y, screen.width() - width * 2, "WRITE", TFT_WHITE, TFT_DARKGREEN);
    screen.setTextDatum(top_left);
    return;
  }
  screen.setCursor(8, 10);
  screen.println("HWBridge");
  screen.printf("Wi-Fi %s\n", WiFi.localIP().toString().c_str());
  screen.printf("HTTPS %s / USB %s\n", server ? "ON" : "OFF", keyboardReady.load() ? "ON" : "OFF");
  screen.printf("Camera %s / HID %s\n", cameraEnabled.load() ? "ON" : "OFF",
                beforeDeadline(armUntil.load()) ? "ARMED" : "OFF");
  screen.printf("VBUS %s BLE %s UART %s\n", usbPowerSafe ? "OFF" : "CHECK",
                ble_status::initialized()?"INIT":"OFF",uart_capture::ready()?"RX":"OFF");
  const bool settingUp = beforeDeadline(setupUntil);
  if (settingUp) screen.printf("USB setup: %lu s\n", static_cast<unsigned long>((setupUntil - millis() + 999) / 1000));
  const int middle = screen.width() / 2;
  const int top = screen.height() - 2 * buttonRowHeight;
  const int bottom = top + buttonRowHeight;
  const int rightWidth = screen.width() - middle;
  screen.setTextDatum(middle_center);
  if(ram_boot::available()){
    screen.drawRect(screen.width()-150,4,72,26,TFT_WHITE);
    screen.drawString("BOOT",screen.width()-114,17);
  }
  screen.drawRect(screen.width() - 76, 4, 76, 26, TFT_WHITE);
  screen.drawString("SD CARD", screen.width() - 38, 17);
  drawButton(0, top, middle, "CAMERA", TFT_WHITE, TFT_BLACK);
  drawButton(middle, top, rightWidth, settingUp ? "SETUP ON" : "SETUP", TFT_WHITE,
             settingUp ? TFT_DARKGREEN : TFT_BLACK);
  drawButton(0, bottom, middle, "ARM 1 KEY", TFT_WHITE, TFT_BLACK);
  drawButton(middle, bottom, rightWidth, "STOP", TFT_RED, TFT_BLACK);
  screen.setTextDatum(top_left);
}

void enterSdReader(bool writable) {
  if (!usbPowerSafe || !usbMounted.load() || !actionLock || !ram_boot::empty() || xSemaphoreTake(actionLock, 0) != pdTRUE) return;
  disarm();
  cameraEnabled.store(false);
  keyboardReady.store(false);
  setupUntil = 0;
  xSemaphoreGive(actionLock);
  auto &screen = CoreS3.Display;
  screen.fillScreen(TFT_BLACK);
  screen.setCursor(8, 10);
  uart_capture::stop();
  ble_status::poll(false,false,false);
  screen.println(writable ? "SD reader: read/write" : "SD reader: read only");
  screen.println("Eject on the computer");
  screen.println("before removing the card.");
  screen.println("Then reset for DeckBridge.");
  // The LCD and card share SPI. Finish screen writes before the USB task owns the card.
  if (!sd_reader::open(writable)) {
    screen.fillScreen(TFT_BLACK);
    screen.setCursor(8, 10);
    screen.println("Could not read microSD.");
    screen.println("Check card, then reset.");
  } else {
    // Re-enumerate so the host checks capacity after media becomes present.
    tud_disconnect();
    delay(250);
    tud_connect();
  }
}
}  // namespace

void setup() {
  ram_boot::capture_memory(0);
  auto config = M5.config();
  config.output_power = false;
  CoreS3.begin(config);
  if (CoreS3.Display.width() < CoreS3.Display.height()) {
    CoreS3.Display.setRotation((CoreS3.Display.getRotation() + 1) & 3);
  }
  CoreS3.Power.setUsbOutput(false);
  usbPowerSafe = !CoreS3.Power.getUsbOutput();
  actionLock = xSemaphoreCreateMutex();
  snprintf(bootId, sizeof(bootId), "%08lx%08lx", static_cast<unsigned long>(esp_random()),
           static_cast<unsigned long>(esp_random()));
  ram_boot::capture_memory(1);
  if(usbPowerSafe&&actionLock)ram_boot::init();
#if !HWBRIDGE_DEV_SKIP_CAMERA
  cameraReady = CoreS3.Camera.begin();
#endif
  ram_boot::capture_memory(2);
  if (usbPowerSafe && actionLock) {
    USB.productName("DeckBridge CoreS3");
    USB.onEvent(usbEvent);
    keyboard.begin();
    console.setRxBufferSize(2048);
    console.enableReboot(false);
    console.begin();
    sd_reader::configure();
    USB.begin();
  }
  preferences.begin("deckbridge", false);
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);
  WiFi.onEvent([](arduino_event_id_t) {
    wifiConnected.store(false);
    handleWifiDisconnect();
  }, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
  const String ssid = preferences.getString("ssid");
  if (!ssid.isEmpty()) WiFi.begin(ssid.c_str(), preferences.getString("password").c_str());
  uart_capture::begin();
  ble_status::begin();
  ram_boot::capture_memory(3);
  drawScreen();
}

void loop() {
  processConsole();
  sendPendingReboot();
  sendPendingChat();
  if (sd_reader::state() != sd_reader::State::Off && sd_reader::state()!=sd_reader::State::Virtual) {
    ram_boot::bootstrap_ready(usbLinkGeneration.load(),false);
    delay(10);
    return;
  }
  CoreS3.update();
  const bool connected = WiFi.status() == WL_CONNECTED;
  if (wifiConnected.exchange(connected) && !connected) handleWifiDisconnect();
  uart_capture::poll();
  ble_status::poll(connected,cameraReady&&cameraEnabled.load(),keyboardReady.load());
  if (setupPage == SetupPage::Connecting && connected && WiFi.SSID() == selectedSsid) {
    preferences.putString("ssid", selectedSsid);
    preferences.putString("password", screenPassword);
    explicit_bzero(screenPassword, sizeof(screenPassword));
    passwordLength = 0;
    setupUntil = 0;
    WiFi.scanDelete();
    setupPage = SetupPage::Home;
  } else if (setupPage == SetupPage::Connecting && !beforeDeadline(connectUntil)) {
    WiFi.disconnect();
    const String previousSsid = preferences.getString("ssid");
    if (!previousSsid.isEmpty()) WiFi.begin(previousSsid.c_str(), preferences.getString("password").c_str());
    explicit_bzero(screenPassword, sizeof(screenPassword));
    passwordLength = 0;
    passwordRejected = true;
    setupPage = SetupPage::Password;
  }
  serviceHttps(connected);
  if (usbMounted.load() && !usbSuspended.load() && !keyboardReady.load() && keyboard.ready() &&
      xSemaphoreTake(actionLock, 0) == pdTRUE) {
    const uint32_t revision = safetyRevision.load();
    if (keyboard.report(0) && revision == safetyRevision.load() && usbMounted.load() && !usbSuspended.load()) {
      keyboardReady.store(true);
    }
    xSemaphoreGive(actionLock);
  }
  const auto touch = CoreS3.Touch.getDetail();
  if (touch.wasPressed()) {
    ++touchCount;
    touchX = touch.x;
    touchY = touch.y;
  }
  const int middle = CoreS3.Display.width() / 2;
  const int bottom = CoreS3.Display.height() - buttonRowHeight;
  if(touch.wasPressed()&&bootMenu){
    if(touch.x>=0&&touch.x<CoreS3.Display.width()&&touch.y>=bottom&&touch.y<CoreS3.Display.height()){
      int btn=touch.x*3/CoreS3.Display.width();
      char sha[65],commit[41];auto state=ram_boot::summary(sha,commit);
      if(btn==0){bootMenu=false;}
      else if(btn==1){
        if(state==BootGate::Empty&&connected&&sd_reader::state()==sd_reader::State::Off)ram_boot::arm();
        else if(state==BootGate::Exposed){
          // Local operator asserts the target has stopped reading. No HTTP
          // endpoint can disconnect or activate the storage device.
          disarm();
          if(tud_disconnect()){delay(250);sd_reader::hide_virtual(true);tud_connect();}
        }else ram_boot::cancel();
      }else if(state==BootGate::Ready&&usbPowerSafe&&sd_reader::state()==sd_reader::State::Off){
        disarm();
        if(tud_disconnect()){delay(250);sd_reader::open_virtual();tud_connect();}
      }
      drawScreen();return;
    }
  }else if (touch.wasPressed() && sdMenu) {
    if (touch.x >= 0 && touch.x < CoreS3.Display.width() && touch.y >= bottom && touch.y < CoreS3.Display.height()) {
      const int button = touch.x * 3 / CoreS3.Display.width();
      if (button == 0) { sdMenu = false; drawScreen(); }
      else enterSdReader(button == 2);
      return;
    }
  } else if (touch.wasPressed() && setupPage != SetupPage::Home) {
    setupTouch(touch.x, touch.y);
    drawScreen();
  } else if(touch.wasPressed()&&ram_boot::available()&&touch.x>=CoreS3.Display.width()-150&&
             touch.x<CoreS3.Display.width()-78&&touch.y>=4&&touch.y<30){
    disarm();bootMenu=true;drawScreen();
  } else if (touch.wasPressed() && touch.x >= CoreS3.Display.width() - 76 && touch.x < CoreS3.Display.width() &&
             touch.y >= 4 && touch.y < 30) {
    disarm();
    if(ram_boot::empty())sdMenu = true;
    drawScreen();
  } else if (touch.wasPressed() && touch.x >= 0 && touch.x < CoreS3.Display.width() &&
      touch.y >= bottom - buttonRowHeight && touch.y < CoreS3.Display.height()) {
    if (touch.y < bottom && touch.x < middle) {
      cameraEnabled.store(cameraReady && !cameraEnabled.load());
    } else if (touch.y < bottom) {
      startWifiSetup();
    } else if (touch.x < middle) {
      if (connected && keyboardReady.load() && usbMounted.load() && !usbSuspended.load()) {
        armEpoch.fetch_add(1);
        armUntil.store(millis() + armDurationMs);
      }
    } else {
      disarm();
      cameraEnabled.store(false);
      uart_capture::stop();
      ram_boot::cancel();
      setupUntil = 0;
    }
    drawScreen();
  }
  static uint32_t nextDraw = 0;
  const uint32_t bootstrapLink=usbLinkGeneration.load();
  if (ram_boot::bootstrap_ready(bootstrapLink,bootstrapMediaSafe())) {
    // The composite interface already exists. Publish an immutable medium
    // without a forced USB disconnect or a Deck reboot.
    if(!bootstrapMediaSafe()||bootstrapLink!=usbLinkGeneration.load()||
       !sd_reader::open_virtual(true))ram_boot::cancel_bootstrap();
  }
  if (!beforeDeadline(nextDraw)) {
    drawScreen();
    nextDraw = millis() + 1000;
  }
  delay(10);
}
