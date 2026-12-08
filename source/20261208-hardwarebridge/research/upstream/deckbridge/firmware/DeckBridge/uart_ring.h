#pragma once
#include <stddef.h>
#include <stdint.h>
// Caller serializes access. No allocation, no target writes.
class UartRing {
 public:
  static constexpr size_t capacity=4096;
  struct Page { uint64_t oldest,start,next,end,dropped; size_t bytes; };
  void append(const uint8_t* src,size_t n) {
    for(size_t i=0;i<n;i++) { data_[end_%capacity]=src[i]; ++end_; }
  }
  bool read(uint64_t cursor,uint8_t* dst,size_t limit,Page& p) const {
    if(!dst || !limit || limit>512 || cursor>end_) return false;
    p.oldest=end_>capacity?end_-capacity:0;
    p.start=cursor<p.oldest?p.oldest:cursor;
    p.dropped=p.start-cursor; p.end=end_;
    p.bytes=static_cast<size_t>((end_-p.start)<limit?(end_-p.start):limit);
    for(size_t i=0;i<p.bytes;i++)dst[i]=data_[(p.start+i)%capacity];
    p.next=p.start+p.bytes; return true;
  }
 private:
  uint8_t data_[capacity]={};
  uint64_t end_=0;
};
