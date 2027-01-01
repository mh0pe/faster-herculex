/* solve PUZZLE OUT: one puzzle. HX_TURNS_OLD=1 asks HerculeX's own solver, else the new one directly, without its way back. */
#include "level_solver.c"
#include "common.h"

int main(int c, char **v) {
    if (c < 3) return 2;
    Puz z = load(v[1]);
    int32_t *x = calloc(z.n + 1, 4);
    int64_t lg[3] = {0};
    double t = now();
    int64_t r = getenv("HX_TURNS_OLD") ? hx_level_minimize(z.n, z.m, z.p, z.q, z.k, z.up, z.dn, x, 32, lg)
                                       : hx_turns_minimize(z.n, z.m, z.p, z.q, z.k, z.up, z.dn, x, 32, lg);
    printf("cuts %lld lowest price %lld seconds %.3f\n", (long long)r, (long long)lg[2], now() - t);
    FILE *h = fopen(v[2], "wb");
    if (r <= 0 || !h) return 1;
    fwrite(x, 4, z.n, h);
    return fclose(h) != 0;
}
