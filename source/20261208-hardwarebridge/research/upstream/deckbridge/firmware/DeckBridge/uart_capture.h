#pragma once
#include <esp_http_server.h>
namespace uart_capture {
bool begin();
void poll();
void stop();
bool ready();
esp_err_t respond(httpd_req_t* request,const char* boot_id);
}
