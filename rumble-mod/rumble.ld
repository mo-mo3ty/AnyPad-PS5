SECTIONS {
  . = 0x23300;
  .text : {
    *(.text.entry)
    *(.text .text.*)
    *(.rodata .rodata.*)
  }
  . = 0x23900;
  .bss (NOLOAD) : {
    *(.bss .bss.* COMMON)
  }
  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) *(.llvm_addrsig) }
}
