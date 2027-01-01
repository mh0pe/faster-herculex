#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
typedef struct{int64_t n,m;int32_t*p,*q,*k,*up,*dn;}Puz;
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+1e-9*t.tv_nsec;}
static Puz load(const char*f){Puz z;FILE*h=fopen(f,"rb");if(!h||fread(&z.n,8,1,h)!=1||fread(&z.m,8,1,h)!=1)exit(1);
 int32_t**a[5]={&z.p,&z.q,&z.k,&z.up,&z.dn};for(int i=0;i<5;i++){*a[i]=malloc(4*(z.m+1));if(fread(*a[i],4,z.m,h)!=(size_t)z.m)exit(1);}fclose(h);return z;}
static uint64_t rng_next(uint64_t*s){*s+=UINT64_C(0x9e3779b97f4a7c15);uint64_t z=*s;z=(z^(z>>30))*UINT64_C(0xbf58476d1ce4e5b9);z=(z^(z>>27))*UINT64_C(0x94d049bb133111eb);return z^(z>>31);}
