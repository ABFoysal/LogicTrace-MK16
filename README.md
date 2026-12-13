# LogicTrace-MK16 · Eight-channel logic capture

LogicTrace records short digital transactions and exports the sampled waveform for inspection in GTKWave.

## Hardware and software

STM32F103C8T6, passive probe adapter, KiCad 10, Arm GNU tools, Python and a 3.3 V UART adapter.

## Working principle

TIM2 requests a DMA sample every 2 µs. An 8,192-byte circular buffer holds 16.384 ms at the nominal 500 kS/s rate. The firmware stops acquisition before sending the frame.

## System design

D0–D7 map to PA0–PA7. Connect a common ground and use 3.3 V logic only. The adapter has no level shifting or isolation. See [probe wiring and triggering](Hardware/operation.md).

## Results

Synthetic decoding recovers UART text OK, SPI bytes A5 and 3C, I²C bytes 90 and 2D with ACKs, and a 1 kHz PWM signal at 35% duty.

![Synthetic digital waveforms with decoded transactions](Results/demo.png)

## Project files

[Board render](Images/board.png) · [KiCad](KiCad/LogicTrace-MK16.kicad_pro) · [Schematic](Hardware/LogicTrace-MK16.svg) · [BOM](Hardware/bom.csv) · [Fabrication](Fabrication/) · [Firmware](Firmware/) · [VCD](Results/demo.vcd) · [Events](Results/demo.csv) · [Host test log](Results/tests.log)

## How to run

Host tests use Python 3.12 and GCC or Zig 0.14.1. The demo regenerates the synthetic example in Results.

```powershell
python -m pip install -r requirements.txt
python Tools/analyzer.py --demo
python Tests/verify.py
./Firmware/build.ps1
```

Use PowerShell 7 and Arm GNU GCC. Open the VCD in GTKWave. For a first bench check, use a known slow signal such as 1 kHz PWM.

## Validation status and limitations

Host tests cover packet integrity, incomplete SPI transactions and protocol decoding. KiCad checks cover connectivity. DMA throughput and clock accuracy are unmeasured. The nominal sample rate cannot resolve a 1 MHz SPI clock.

[Automated checks](.github/workflows/checks.yml) · [Tests](Tests/)
