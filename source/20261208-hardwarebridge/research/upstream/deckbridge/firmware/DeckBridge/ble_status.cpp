#include <Arduino.h>
#include <atomic>
#include "local_config.h"
#include "ble_status.h"
#ifndef HWBRIDGE_BLE
#define HWBRIDGE_BLE 0
#endif
#if HWBRIDGE_BLE
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
namespace {
std::atomic<bool> started{false},restart{false};
std::atomic<unsigned> flags{0};
constexpr char svc[]="d3db0001-60bd-4a21-9043-f18a3e710001";
constexpr char chr[]="d3db0001-60bd-4a21-9043-f18a3e710002";
class Reader : public BLECharacteristicCallbacks {
  void onRead(BLECharacteristic* c,esp_ble_gatts_cb_param_t*) override {
    unsigned f=flags.load();char v[64];
    snprintf(v,sizeof(v),"DB2;BLE=1;WIFI=%d;CAM=%d;HID=%d;MSC=0;ARM=0",
      !!(f&1),!!(f&2),!!(f&4));
    c->setValue(String(v));
  }
};
class ServerEvents : public BLEServerCallbacks {
  void onDisconnect(BLEServer*,esp_ble_gatts_cb_param_t*) override {restart.store(true);}
};
}
namespace ble_status {
bool begin(){
  BLEDevice::init("HardwareBridge");
  auto* server=BLEDevice::createServer();
  if(!server)return false;
  server->setCallbacks(new ServerEvents());
  auto* service=server->createService(svc);
  if(!service)return false;
  auto* status=service->createCharacteristic(chr,BLECharacteristic::PROPERTY_READ);
  if(!status)return false;
  status->setAccessPermissions(ESP_GATT_PERM_READ);
  status->setCallbacks(new Reader());
  status->setValue("DB2;BLE=1;WIFI=0;CAM=0;HID=0;MSC=0;ARM=0");
  service->start();
  auto* advertising=BLEDevice::getAdvertising();
  advertising->addServiceUUID(svc);advertising->setScanResponse(true);
  BLEDevice::startAdvertising();
  started.store(true);return true;
}
void poll(bool wifi,bool camera,bool hid){
  flags.store((wifi?1:0)|(camera?2:0)|(hid?4:0));
  if(started.load()&&restart.exchange(false))BLEDevice::startAdvertising();
}
bool initialized(){return started.load();}
}
#else
namespace ble_status {
bool begin(){return false;}
void poll(bool,bool,bool){}
bool initialized(){return false;}
}
#endif
