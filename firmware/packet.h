#pragma once
#include "frame.h"
enum {N=8192};
static inline void transmit(const volatile uint8_t *samples,unsigned first,uint8_t status,uint8_t command){
    const uint32_t fs=500000;
    uint8_t header[]={'L','1',status,command,(uint8_t)fs,(uint8_t)(fs>>8),(uint8_t)(fs>>16),(uint8_t)(fs>>24)};
    uint16_t crc=0xffff;
    for(unsigned j=0;j<sizeof header;j++){
        crc=crc_step(crc,header[j]);
        send_byte(header[j]);
    }
    if(!status)for(unsigned j=0;j<N;j++){
        uint8_t byte=samples[(first+j)&(N-1)];
        crc=crc_step(crc,byte);
        send_byte(byte);
    }
    send_byte(crc);send_byte(crc>>8);
}
