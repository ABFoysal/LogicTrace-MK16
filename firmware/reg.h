#pragma once
#include "drivers.h"
#ifdef TEST
volatile uint32_t *mock(unsigned addr);
#define REG(x) (*mock(x))
#else
#define REG(x) (*(volatile uint32_t *)(x))
#endif
enum { RCC=0x40021000,U=0x40013800,S=0x40013000,I=0x40005400,T=0x40000000,D=0x40012400 };
static inline bool wait_bit(unsigned addr,unsigned bit,bool set){
    for(unsigned n=0;n<50000;n++)
        if(!!(REG(addr)&(1u<<bit))==set)return true;
    return false;
}
