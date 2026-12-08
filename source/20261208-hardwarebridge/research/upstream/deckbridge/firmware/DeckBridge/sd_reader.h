#pragma once

#include <stdint.h>

namespace sd_reader {
enum class State { Off, ReadOnly, ReadWrite, Ejected, Error, Virtual };

void configure();
bool open(bool writable);
bool open_virtual(bool automatic=false);
bool hide_virtual(bool disconnected);
bool virtual_present();
State state();
uint64_t capacity();
const char *status();
}  // namespace sd_reader
