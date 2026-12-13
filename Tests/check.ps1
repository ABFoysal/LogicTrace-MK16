param([string]$Zig='zig',[string]$Python='python')
$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    foreach($name in 'crc','wire'){
        & $Zig cc -Wall -Werror "Tests/$name.c" -o "$name.exe"
        if($LASTEXITCODE){throw 'Native build failed'}
    }
    ./crc.exe
    if($LASTEXITCODE){throw 'CRC failed'}
    & $Python -m unittest discover -s Tests -v
    if($LASTEXITCODE){throw 'Host tests failed'}
    & $Python Tests/check_wire.py
    if($LASTEXITCODE){throw 'Wire tests failed'}
} finally {Pop-Location}
