#include <stdint.h>
extern uint32_t _stack,_load,_data,_enddata,_bss,_endbss;
extern int main(void);
void reset(void){
    uint32_t *p=&_data,*s=&_load;
    while(p<&_enddata)*p++=*s++;
    for(p=&_bss;p<&_endbss;)*p++=0;
    main();
    for(;;){}
}
void trap(void){for(;;){}}
void SysTick_Handler(void);
#ifdef RTOS
void SVC_Handler(void),PendSV_Handler(void);
#else
#define SVC_Handler trap
#define PendSV_Handler trap
#endif
__attribute__((section(".vectors"),used))
void (*const vectors[])(void)={
    (void(*)(void))&_stack,reset,trap,trap,trap,trap,trap,0,0,0,0,SVC_Handler,trap,0,PendSV_Handler,SysTick_Handler,
    [16 ... 75]=trap
};
