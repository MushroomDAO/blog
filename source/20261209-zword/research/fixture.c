#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
__attribute__((noinline)) uint32_t calc_fee(uint32_t n) {
    return n < 10 ? n * 3 : n * 3 + 7;
}
int main(int argc, char **argv) {
    uint32_t n = argc > 1 ? (uint32_t)strtoul(argv[1], NULL, 10) : 12;
    printf("zword-review:%u\n", calc_fee(n));
    return 0;
}
