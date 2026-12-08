#include <Arduino.h>
#include <driver/uart.h>
#include <atomic>
#include <stdio.h>
#include "local_config.h"
#include "uart_capture.h"
#include "uart_ring.h"
#ifndef HWBRIDGE_PORTC_RX
#define HWBRIDGE_PORTC_RX 0
#endif

namespace uart_capture {
static std::atomic<bool> enabled{false};
static esp_err_t unavailable(httpd_req_t* request,const char* message){
  httpd_resp_set_status(request,"503 Service Unavailable");
  return httpd_resp_sendstr(request,message);
}
#if HWBRIDGE_PORTC_RX
static UartRing ring;
static SemaphoreHandle_t lock=nullptr;
static constexpr uart_port_t port=UART_NUM_1;
bool begin() {
  if(enabled.load())return true;
  // Dedicated CoreS3 Port C RX=G18. Do not attach TX, flow control or reset.
  // Explicitly opt in only after checking connector, 3.3V logic and ownership.
  uart_config_t cfg={};
  cfg.baud_rate=115200;cfg.data_bits=UART_DATA_8_BITS;
  cfg.parity=UART_PARITY_DISABLE;cfg.stop_bits=UART_STOP_BITS_1;
  cfg.flow_ctrl=UART_HW_FLOWCTRL_DISABLE;cfg.source_clk=UART_SCLK_DEFAULT;
  lock=xSemaphoreCreateMutex();
  if(!lock)return false;
  if(uart_is_driver_installed(port))return false;
  if(uart_driver_install(port,2048,0,0,nullptr,0)!=ESP_OK)return false;
  if(uart_param_config(port,&cfg)!=ESP_OK ||
     uart_set_pin(port,UART_PIN_NO_CHANGE,18,UART_PIN_NO_CHANGE,UART_PIN_NO_CHANGE)!=ESP_OK) {
    uart_driver_delete(port);return false;
  }
  enabled.store(true);return true;
}
void poll() {
  if(!enabled.load() || !lock)return;
  uint8_t data[256];
  int n=uart_read_bytes(port,data,sizeof(data),0);
  if(n>0 && xSemaphoreTake(lock,portMAX_DELAY)==pdTRUE) {
    ring.append(data,static_cast<size_t>(n));xSemaphoreGive(lock);
  }
}
void stop(){enabled.store(false);}
// Stopping is latched until reboot. The configured RX stays input only.
static bool number(const char* s,uint64_t& result) {
  result=0;if(!*s)return false;
  for(;*s;s++){if(*s<'0'||*s>'9'||result>(UINT64_MAX-static_cast<unsigned>(*s-'0'))/10)return false;
    result=result*10+static_cast<unsigned>(*s-'0');}
  return true;
}
esp_err_t respond(httpd_req_t* request,const char* boot_id) {
  if(!ready())return unavailable(request,"UART disabled");
  char query[64],cur[24],lim[8];uint64_t cursor,limit;
  if(httpd_req_get_url_query_str(request,query,sizeof(query))!=ESP_OK ||
     httpd_query_key_value(query,"cursor",cur,sizeof(cur))!=ESP_OK ||
     httpd_query_key_value(query,"limit",lim,sizeof(lim))!=ESP_OK ||
     !number(cur,cursor)||!number(lim,limit)||limit<1||limit>512)
    return httpd_resp_send_err(request,HTTPD_400_BAD_REQUEST,"invalid cursor or limit");
  uint8_t bytes[512];UartRing::Page p;
  if(xSemaphoreTake(lock,pdMS_TO_TICKS(20))!=pdTRUE)
    return unavailable(request,"UART busy");
  bool ok=enabled.load()&&ring.read(cursor,bytes,static_cast<size_t>(limit),p);
  xSemaphoreGive(lock);
  if(!ok)return httpd_resp_send_err(request,HTTPD_400_BAD_REQUEST,"cursor outside current boot");
  char hex[1025];const char digits[]="0123456789abcdef";
  for(size_t i=0;i<p.bytes;i++){hex[2*i]=digits[bytes[i]>>4];hex[2*i+1]=digits[bytes[i]&15];}
  hex[2*p.bytes]=0;
  char body[1390];
  int n=snprintf(body,sizeof(body),
    R"({"boot_id":"%s","oldest":%llu,"start":%llu,"next":%llu,"end":%llu,"dropped":%llu,"data_hex":"%s"})",
    boot_id,(unsigned long long)p.oldest,(unsigned long long)p.start,
    (unsigned long long)p.next,(unsigned long long)p.end,(unsigned long long)p.dropped,hex);
  if(n<0||static_cast<size_t>(n)>=sizeof(body)||!ready())
    return unavailable(request,"UART stopped");
  httpd_resp_set_type(request,"application/json");
  httpd_resp_set_hdr(request,"Cache-Control","no-store");
  return httpd_resp_send(request,body,n);
}
#else
bool begin(){return false;}
void poll(){}
void stop(){}
esp_err_t respond(httpd_req_t* request,const char*){
  return unavailable(request,"UART disabled");
}
#endif
bool ready(){return enabled.load();}
}
