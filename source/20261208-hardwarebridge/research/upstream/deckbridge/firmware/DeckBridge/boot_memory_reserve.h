#pragma once
#include <atomic>
#include <cstddef>

// Reserve the first upload's metadata and scratch before camera/network/TLS.
// Each successful take transfers ownership to the caller; later takes use
// the same explicit allocator. prepare/clear are setup-only operations.
class BootMemoryReserve {
public:
    using Allocate = void *(*)(size_t);
    using Release = void (*)(void *);
    BootMemoryReserve(Allocate allocate, Release release, size_t index_bytes, size_t scratch_bytes)
        : allocate_(allocate), release_(release), index_bytes_(index_bytes), scratch_bytes_(scratch_bytes) {}
    BootMemoryReserve(const BootMemoryReserve&) = delete;
    BootMemoryReserve& operator=(const BootMemoryReserve&) = delete;
    ~BootMemoryReserve() { clear(); }
    bool prepare() {
        if (index_.load() || scratch_.load()) return false;
        void *index = allocate_(index_bytes_);
        if (!index) return false;
        void *scratch = allocate_(scratch_bytes_);
        if (!scratch) { release_(index); return false; }
        index_.store(index);
        scratch_.store(scratch);
        return true;
    }
    void clear() {
        if (void *p = index_.exchange(nullptr)) release_(p);
        if (void *p = scratch_.exchange(nullptr)) release_(p);
    }
    void *take_index() {
        if (void *p = index_.exchange(nullptr)) return p;
        return allocate_(index_bytes_);
    }
    void *take_scratch() {
        if (void *p = scratch_.exchange(nullptr)) return p;
        return allocate_(scratch_bytes_);
    }
private:
    Allocate allocate_;
    Release release_;
    const size_t index_bytes_, scratch_bytes_;
    std::atomic<void *> index_{nullptr}, scratch_{nullptr};
};
