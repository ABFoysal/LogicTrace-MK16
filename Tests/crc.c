#define HOST
#include "../Firmware/frame.h"
#include <assert.h>
#include <stdio.h>
int main(void){
    const char *text="123456789";
    uint16_t crc=0xffff;
    while(*text)crc=crc_step(crc,*text++);
    assert(crc==0x29b1);
    puts("CRC-16/CCITT-FALSE check vector passed");
}
