#pragma once
namespace ble_status {
bool begin();
void poll(bool wifi,bool camera,bool hid);
bool initialized();
}
