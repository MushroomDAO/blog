#include <cassert>
#include <cstdlib>
#include <vector>
#include "boot_image.h"
#include "boot_memory_reserve.h"
static int allocations, releases, allowance;
static void* reserve_alloc(size_t size) {
    if (!allowance) return nullptr;
    --allowance;
    ++allocations;
    return std::malloc(size);
}
static void reserve_free(void* p) {
    if (p) ++releases;
    std::free(p);
}
int main(){
 // Allocation failure cannot leave a partially reserved first upload.
 {
   BootMemoryReserve reserve(reserve_alloc,reserve_free,128,4096);
   allowance=1;
   assert(!reserve.prepare() && allocations==1 && releases==1);
   allowance=2;
   assert(reserve.prepare() && allocations==3);
   allowance=0; // e.g. networking consumes the remaining heap.
   void* index=reserve.take_index();
   void* scratch=reserve.take_scratch();
   assert(index && scratch && reserve.take_index()==nullptr && reserve.take_scratch()==nullptr);
   reserve_free(index);reserve_free(scratch);
   assert(allocations==releases);
   allowance=2;
   assert(reserve.prepare());
   reserve.clear();
   assert(allocations==releases);
 }
 const char approved[]="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
 const char other[]="bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";
 BootGate connecting;
 assert(!connecting.cancel(false)&&connecting.bootstrap_available(1));
 assert(!connecting.cancel(true)&&!connecting.bootstrap_available(2));
 BootGate automatic;
 assert(!automatic.begin_bootstrap(1,"",approved));
 assert(!automatic.begin_bootstrap(1,approved,other));
 assert(automatic.begin_bootstrap(1,approved,approved));
 assert(!automatic.begin_bootstrap(2,approved,approved));
 assert(!automatic.expose(true));
 assert(automatic.finish(true)&&automatic.bootstrap_ready(3));
 assert(!automatic.expose());
 assert(automatic.expose(true)&&!automatic.cancel());
 assert(automatic.retire(true)&&!automatic.begin_bootstrap(4,approved,approved));
 BootGate canceled;
 assert(canceled.begin_bootstrap(1,approved,approved));
 assert(!canceled.cancel()&&!canceled.finish(true));
 assert(!canceled.begin_bootstrap(2,approved,approved));
 BootGate expired;
 assert(expired.begin_bootstrap(1,approved,approved)&&expired.finish(true));
 assert(!expired.bootstrap_ready(BootGate::bootstrap_window_ms));
 assert(expired.expire_bootstrap(BootGate::bootstrap_window_ms));
 assert(!expired.expose(true)&&!expired.bootstrap_available(1));
 BootGate idle_wait(true);
 const uint32_t late=0xffffff80u;
 assert(idle_wait.bootstrap_available(late));
 assert(!idle_wait.begin_bootstrap(late,approved,other));
 assert(idle_wait.begin_bootstrap(late,approved,approved));
 assert(idle_wait.finish(true)&&idle_wait.bootstrap_ready(late+1));
 assert(!idle_wait.bootstrap_ready(late+BootGate::bootstrap_window_ms));
 assert(idle_wait.expire_bootstrap(late+BootGate::bootstrap_window_ms));
 assert(!idle_wait.bootstrap_available(late+BootGate::bootstrap_window_ms+1));
 BootGate idle_stopped(true);
 assert(!idle_stopped.cancel(true)&&!idle_stopped.bootstrap_available(late));

 BootGate g;assert(!g.expose());assert(!g.begin(0,0));
 assert(g.arm(10,1));assert(!g.arm(11,2));assert(!g.begin(12,2));
 assert(g.begin(12,1));assert(!g.expose());assert(!g.cancel());assert(!g.finish(true));
 assert(g.state==BootGate::Empty);assert(g.arm(20,2));assert(g.begin(21,2));assert(g.finish(true));
 assert(g.expose());assert(!g.cancel());assert(!g.arm(30,3));assert(!g.retire(false));
 assert(g.retire(true));assert(g.arm(0xfffffff0u,3));assert(g.live(0x10));g.expire(60000);assert(g.state==BootGate::Empty);
 uint64_t p;assert(db_boot_bounds(DB_BOOT_SECTORS-1,511,1,p)&&p==DB_BOOT_SIZE-1);
 assert(!db_boot_bounds(DB_BOOT_SECTORS-1,511,2,p));assert(!db_boot_bounds(0,512,1,p));
 assert(!db_boot_bounds(DB_BOOT_SECTORS,0,1,p));assert(!db_boot_bounds(0,0,SIZE_MAX,p));
 std::vector<uint8_t> image(DB_BOOT_SIZE);image[510]=0x55;image[511]=0xaa;
 image[450]=0xef;image[455]=8;image[459]=24;image[1048576+510]=0x55;image[1048576+511]=0xaa;
 assert(db_boot_mbr(image.data(),image.size()));

 BootImage sparse(std::malloc, std::free);
 assert(sparse.store_page(0, image.data()));
 assert(sparse.store_page(1, image.data() + BootImage::page_bytes));
 assert(!sparse.bootable_layout());
 image[2 * BootImage::page_bytes] = 0x51;
 assert(sparse.store_page(2, image.data() + 2 * BootImage::page_bytes));
 assert(sparse.store_page(1048576 / BootImage::page_bytes, image.data() + 1048576));
 assert(sparse.bootable_layout());
 uint8_t across[4] = {};
 assert(sparse.read(2 * BootImage::page_bytes - 2, across, sizeof(across)));
 assert(across[0] == 0 && across[1] == 0 && across[2] == 0x51 && across[3] == 0);
 assert(!sparse.read(DB_BOOT_SIZE - 1, across, sizeof(across)));
 BootImage exhausted([](size_t) -> void * { return nullptr; }, std::free);
 assert(!exhausted.store_page(0, image.data()));

 image[459]=25;assert(!db_boot_mbr(image.data(),image.size()));
}
