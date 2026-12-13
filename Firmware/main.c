#include "packet.h"
enum {DMA=0x40020000,CH2=DMA+0x1c,EXTI=0x40010400};
static volatile uint8_t ring[N];

static unsigned cursor(void){return (N-REG(CH2+4))&(N-1);}
static int capture(int trigger){
    REG(T)=0; REG(T+12)=0;
    REG(CH2)=0;REG(DMA+4)=0xf0;
    REG(CH2+4)=N;
    REG(CH2+8)=A+8; // GPIOA IDR, low eight bits
    REG(CH2+12)=(uint32_t)ring;
    REG(T+40)=0;REG(T+44)=15;REG(T+20)=1;REG(T+16)=0;
    REG(CH2)=(3<<12)|(1<<8)|(1<<7)|(1<<5)|1; // 16 to 8, increment, circular
    REG(T+12)=1<<8;REG(T)=1;
    uint32_t start=ticks;
    int status=0;
    if(trigger){
        while(cursor()<4096)if(ticks-start>30){status=2;goto done;}
        REG(EXTI+20)=1;
        while(!(REG(EXTI+20)&1))if(ticks-start>=3000){status=1;goto done;}
        unsigned event=cursor();
        start=ticks;
        while(((cursor()-event)&(N-1))<4096)
            if(ticks-start>30){status=2;goto done;}
    }else{
        while(!(REG(DMA)&(1<<5)))if(ticks-start>30){status=2;goto done;}
    }
done:
    REG(T)=0;REG(CH2)=0;
    if(REG(DMA)&(1<<7))status=2;
    return status;
}
int main(void){
    io_init();tick_init();
    REG(RCC+20)|=1; REG(RCC+28)|=1;
    REG(A)=0x44444444;
    REG(EXTI+12)|=1;REG(EXTI)|=1; // Latch PA0 falling edges. NVIC line stays disabled.
    for(;;){
        int c=uart_rx();
        if(c!='c'&&c!='t')continue;
        int status=capture(c=='t');
        transmit(ring,cursor(),status,c);
    }
}
