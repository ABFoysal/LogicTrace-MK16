#pragma once
#include <stdint.h>
static inline uint16_t crc_step(uint16_t crc,uint8_t b){
    crc^=(uint16_t)b<<8;
    for(unsigned bit=0;bit<8;bit++)
        crc=(crc&0x8000)?(crc<<1)^0x1021:crc<<1;
    return crc;
}
#ifndef HOST
#include "reg.h"
static inline void send_byte(uint8_t x){
    while(!(REG(U)&128)){}
    REG(U+4)=x;
}
#endif
