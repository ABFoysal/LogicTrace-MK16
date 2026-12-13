param([string]$Compiler)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    if(!$Compiler){$Compiler=(Get-Command arm-none-eabi-gcc -ErrorAction SilentlyContinue).Source}
    if(!$Compiler){$Compiler=(Get-ChildItem 'C:/ST/*/*/plugins/*gnu-tools*/tools/bin/arm-none-eabi-gcc.exe' | Select-Object -First 1).FullName}
    $tools=Split-Path $Compiler
    & $Compiler -dumpversion
    & $Compiler -mcpu=cortex-m3 -mthumb -Os -Wall -Wextra -Werror -ffunction-sections -fdata-sections -nostdlib '-Tmem.ld' '-Wl,--gc-sections' startup.c io.c main.c -lgcc -o instrument.elf
    if($LASTEXITCODE){throw 'Compile failed'}
    & "$tools/arm-none-eabi-objcopy" -O ihex instrument.elf instrument.hex
    if($LASTEXITCODE){throw 'HEX failed'}
    & "$tools/arm-none-eabi-size" instrument.elf
} finally {Pop-Location}
