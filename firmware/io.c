#include "reg.h"
void io_init(void){
    REG(RCC+24)|=0x401d;
    mode(A,9,11); mode(A,10,4);
    REG(U+8)=69; // 8 MHz / 115200
    REG(U+12)=0x200c;
}
bool mode(unsigned p,unsigned pin,unsigned cfg){
    if((p!=A&&p!=B&&p!=C)||pin>15||cfg>15)return false;
    unsigned addr=p+4*(pin/8),shift=4*(pin%8);
    REG(addr)=(REG(addr)&~(15u<<shift))|(cfg<<shift);
    return true;
}
bool uart_tx(const char *s){
    while(*s){
        if(!wait_bit(U,7,true))return false;
        REG(U+4)=(unsigned char)*s++;
    }
    return true;
}
int uart_rx(void){return REG(U)&32?(int)(REG(U+4)&255):-1;}
volatile uint32_t ticks;
#ifndef RTOS
void SysTick_Handler(void){ticks++;}
void tick_init(void){
    REG(0xe000e014)=7999; REG(0xe000e018)=0; REG(0xe000e010)=7;
}
#endif
