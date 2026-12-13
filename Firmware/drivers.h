#pragma once
#include <stdint.h>
#include <stdbool.h>
enum { A=0x40010800, B=0x40010c00, C=0x40011000 };
void io_init(void);
bool mode(unsigned port,unsigned pin,unsigned config);
bool uart_tx(const char *s);
int uart_rx(void);
void tick_init(void);
extern volatile uint32_t ticks;
