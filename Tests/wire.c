#include "transmit.h"
#include "../Firmware/packet.h"
int main(void){
    static uint8_t buf[N];
    for(unsigned i=0;i<N;i++)buf[i]=i%197;
    transmit(buf,8150,0,'t');
    transmit(buf,0,1,'t');
    return 0;
}
