#include "sd_reader.h"
#include "ram_boot.h"
#include <tusb.h>

#include <SD.h>
#include <USBMSC.h>
#include <atomic>
#include <cstring>
#include <diskio.h>
#include <sd_diskio.h>

namespace sd_reader {
namespace {
constexpr uint32_t sectorSize = 512;
constexpr uint8_t noDrive = 0xff;
constexpr int cardSelect = 4;
USBMSC storage;
std::atomic<State> mode{State::Off};
std::atomic<bool> virtualMediaPresent{false};
uint8_t drive = noDrive;
std::atomic<uint32_t> sectorCount{0};

int32_t transfer(uint32_t lba, uint32_t offset, uint8_t *buffer, uint32_t size, bool write) {
  const State current = mode.load();
  if(current==State::Virtual){
    if(write){tud_msc_set_sense(0,SCSI_SENSE_DATA_PROTECT,0x27,0);return -1;}
    return ram_boot::read(lba,offset,buffer,size);
  }
  if (current != State::ReadOnly && current != State::ReadWrite) return -1;
  if (write && current != State::ReadWrite) return -1;
  uint64_t position = uint64_t(lba) * sectorSize + offset;
  if (!size || position + size > uint64_t(sectorCount.load()) * sectorSize) return -1;

  uint32_t remaining = size;
  uint8_t scratch[sectorSize];
  while (remaining) {
    const uint32_t sector = position / sectorSize;
    const uint32_t start = position % sectorSize;
    if (!start && remaining >= sectorSize) {
      const uint32_t blocks = remaining / sectorSize;
      if ((write ? disk_write(drive, buffer, sector, blocks) : disk_read(drive, buffer, sector, blocks)) != RES_OK) return -1;
      const uint32_t bytes = blocks * sectorSize;
      position += bytes;
      remaining -= bytes;
      buffer += bytes;
      continue;
    }
    const uint32_t bytes = std::min(remaining, sectorSize - start);
    if (disk_read(drive, scratch, sector, 1) != RES_OK) return -1;
    if (write) {
      memcpy(scratch + start, buffer, bytes);
      if (disk_write(drive, scratch, sector, 1) != RES_OK) return -1;
    } else {
      memcpy(buffer, scratch + start, bytes);
    }
    position += bytes;
    remaining -= bytes;
    buffer += bytes;
  }
  if (write && disk_ioctl(drive, CTRL_SYNC, nullptr) != RES_OK) return -1;
  return size;
}
}  // namespace

void configure() {
  storage.vendorID("DeckAI");
  storage.productID("CoreS3 microSD");
  storage.productRevision("0100");
  storage.isWritable(false);
  storage.mediaPresent(false);
  storage.onRead([](uint32_t lba, uint32_t offset, void *buffer, uint32_t size) {
    return transfer(lba, offset, static_cast<uint8_t *>(buffer), size, false);
  });
  storage.onWrite([](uint32_t lba, uint32_t offset, uint8_t *buffer, uint32_t size) {
    return transfer(lba, offset, buffer, size, true);
  });
  storage.onStartStop([](uint8_t, bool start, bool loadEject) {
    const State current = mode.load();
    if(current==State::Virtual){
      // Host eject hides the LUN, but does not free its backing until local
      // retirement and USB detach. Host cannot change or replace the image.
      if(!start&&loadEject){virtualMediaPresent.store(false);storage.mediaPresent(false);}
      return !start;
    }
    if (current != State::ReadOnly && current != State::ReadWrite) return !start;
    if (!start && current == State::ReadWrite && disk_ioctl(drive, CTRL_SYNC, nullptr) != RES_OK) return false;
    if (!start && loadEject) {
      storage.mediaPresent(false);
      mode.store(State::Ejected);
    }
    return true;
  });
}

bool open(bool writable) {
  if (mode.load() != State::Off || !ram_boot::empty()) return false;
  SPI.begin(36, 35, 37, cardSelect);
  drive = sdcard_init(cardSelect, &SPI, 25000000);
  if (drive != noDrive && (disk_initialize(drive) & STA_NOINIT) == 0 &&
      sdcard_sector_size(drive) == sectorSize) {
    const uint32_t sectors = sdcard_num_sectors(drive);
    uint8_t firstSector[sectorSize];
    if (sectors && disk_read(drive, firstSector, 0, 1) == RES_OK && storage.begin(sectors, sectorSize)) {
      sectorCount.store(sectors);
      mode.store(writable ? State::ReadWrite : State::ReadOnly);
      storage.isWritable(writable);
      storage.mediaPresent(true);
      return true;
    }
  }
  mode.store(State::Error);
  return false;
}

bool open_virtual(bool automatic){
  if(mode.load()!=State::Off||!ram_boot::expose(automatic))return false;
  if(!storage.begin(DB_BOOT_SECTORS,512)){ram_boot::retire(true);return false;}
  storage.isWritable(false);sectorCount.store(DB_BOOT_SECTORS);
  mode.store(State::Virtual);storage.mediaPresent(true);virtualMediaPresent.store(true);return true;
}
bool hide_virtual(bool disconnected){
  if(mode.load()!=State::Virtual||!disconnected)return false;
  virtualMediaPresent.store(false);storage.mediaPresent(false);
  if(!ram_boot::retire(true))return false;
  mode.store(State::Off);sectorCount.store(0);return true;
}

State state() { return mode.load(); }
bool virtual_present() { return mode.load() == State::Virtual && virtualMediaPresent.load(); }

uint64_t capacity() { return uint64_t(sectorCount.load()) * sectorSize; }

const char *status() {
  switch (state()) {
    case State::ReadOnly: return "read-only";
    case State::ReadWrite: return "read-write";
    case State::Ejected: return "ejected";
    case State::Error: return "error";
    case State::Off: return "off";
    case State::Virtual: return "virtual-boot-read-only";
  }
  return "error";
}
}  // namespace sd_reader
