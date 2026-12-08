#include <cassert>
#include <cstdint>
#include "uart_ring.h"
int main() {
  UartRing ring; UartRing::Page p; uint8_t out[512],data[5000];
  assert(ring.read(0,out,512,p)&&p.bytes==0);
  for(size_t i=0;i<5000;i++)data[i]=i%251;
  ring.append(data,5000);
  assert(ring.read(0,out,512,p));
  assert(p.oldest==904&&p.start==904&&p.dropped==904&&p.next==1416&&p.end==5000);
  for(size_t i=0;i<p.bytes;i++)assert(out[i]==data[i+904]);
  assert(ring.read(4999,out,512,p)&&p.bytes==1&&out[0]==data[4999]);
  assert(ring.read(5000,out,512,p)&&p.bytes==0);
  assert(!ring.read(5001,out,512,p));assert(!ring.read(0,out,513,p));
  assert(!ring.read(0,nullptr,1,p));
}
