param([string]$Zig='zig',[string]$Python='python')
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    foreach($name in 'crc','wire'){
        & $Zig cc -Wall -Werror "tests/$name.c" -o "$name.exe"
        if($LASTEXITCODE){throw 'Native build failed'}
    }
    ./crc.exe
    if($LASTEXITCODE){throw 'CRC failed'}
    & $Python -m unittest discover -v
    if($LASTEXITCODE){throw 'Host tests failed'}
    & $Python check_wire.py
    if($LASTEXITCODE){throw 'Wire tests failed'}
} finally {Pop-Location}
