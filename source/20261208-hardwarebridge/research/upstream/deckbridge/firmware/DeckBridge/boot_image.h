#pragma once
#include <cstddef>
#include <cstdint>
#include <cstring>
#include "boot_gate.h"

// The wire format is still the full disk image. Retain only populated pages
// so two ordinary boot capsules can coexist in CoreS3 PSRAM.
class BootImage {
public:
    static constexpr size_t page_bytes = 4096;
    using Allocate = void *(*)(size_t);
    using Release = void (*)(void *);

    BootImage(Allocate allocate, Release release) : allocate_(allocate), release_(release) {}
    BootImage(const BootImage &) = delete;
    BootImage &operator=(const BootImage &) = delete;
    ~BootImage() {
        for (auto *page : pages_) {
            if (page) release_(page);
        }
    }

    bool store_page(size_t index, const uint8_t *data) {
        if (!data || index >= page_count || pages_[index]) return false;
        size_t byte=0;
        while(byte<page_bytes && data[byte]==0) ++byte;
        if(byte==page_bytes) return true;
        auto *page=static_cast<uint8_t *>(allocate_(page_bytes));
        if(!page) return false;
        memcpy(page,data,page_bytes);
        pages_[index]=page;
        return true;
    }

    bool read(size_t offset, void *data, size_t size) const {
        if (!data || !size || offset >= DB_BOOT_SIZE || size > DB_BOOT_SIZE-offset) return false;
        auto *out=static_cast<uint8_t *>(data);
        while(size){
            const auto *page=pages_[offset/page_bytes];
            const size_t in_page=offset%page_bytes;
            const size_t remaining=page_bytes-in_page;
            const size_t count=size<remaining?size:remaining;
            if(page) memcpy(out,page+in_page,count);
            else memset(out,0,count);
            offset+=count;
            out+=count;
            size-=count;
        }
        return true;
    }

    bool bootable_layout() const {
        const uint8_t *mbr=pages_[0], *fat=pages_[1048576/page_bytes];
        return mbr && fat && db_boot_sectors(mbr,fat);
    }
private:
    static constexpr size_t page_count=DB_BOOT_SIZE/page_bytes;
    uint8_t *pages_[page_count]={};
    Allocate allocate_;
    Release release_;
};
