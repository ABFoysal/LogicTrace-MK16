ENTRY(reset)
MEMORY {
 FLASH(rx) : ORIGIN = 0x08000000, LENGTH = 64K
 RAM(rwx) : ORIGIN = 0x20000000, LENGTH = 20K
}
_stack = ORIGIN(RAM) + LENGTH(RAM);
SECTIONS {
 .text : { KEEP(*(.vectors)) *(.text*) *(.rodata*) } >FLASH
 .data : { . = ALIGN(4); _data = .; *(.data*) . = ALIGN(4); _enddata = .; } >RAM AT>FLASH
 _load = LOADADDR(.data);
 .bss (NOLOAD) : { _bss = .; *(.bss*) *(COMMON) . = ALIGN(4); _endbss = .; } >RAM
 ASSERT(_endbss < _stack - 1024, "RAM overflow")
}
