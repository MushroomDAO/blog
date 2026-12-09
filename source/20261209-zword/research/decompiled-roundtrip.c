#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
uint64_t calc_fee(uint32_t x0) {
    uint32_t v1 = x0 + (x0 << 1);
    return (uint64_t)(x0 < 0xa ? v1 : v1 + 7);
}
int main(int argc, char **argv) { printf("%llu\n", (unsigned long long)calc_fee((uint32_t)strtoul(argv[1],NULL,10))); return 0; }
