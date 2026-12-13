# LogicTrace-MK16
Abul Bashar Foysal · Eight-channel digital acquisition · STM32F103C8T6

A timer requests DMA reads of eight GPIO inputs. Firmware freezes a circular buffer, then sends one capture over UART. The host checks the frame, decodes several buses and exports a standard VCD waveform for inspection.

![Synthetic UART SPI and I2C demonstration](demo.png)

**Evidence** — Compiled for Cortex-M3. Synthetic protocol tests and C-to-Python serialization checks passed. Clock accuracy, DMA throughput and physical signal integrity remain unmeasured.

## Probe interface

![KiCad render of the input adapter](hardware/board.png)

[KiCad design](hardware/LogicTrace-MK16.kicad_pro) · [Schematic](hardware/views/LogicTrace-MK16.svg) · [Fabrication archive](hardware/LogicTrace-MK16-fab.zip)

36 × 34 mm passive adapter. J1 pins 1–8 are inputs D0–D7. Connect J2 pins 1–8 to CoreBoard-STM32-MK15 PA0–PA7 in order. Pin 9 on each header is ground. Connect a common ground before attaching powered signals. Operate on 3.3 V logic only. No isolation, level shifting or active overvoltage protection. Keep leads short. Each path uses 1 kΩ series and 100 kΩ pull-down. At 3.3 V a low-impedance driver sees about 33 µA static load. With assumed 50 pF input and wiring capacitance, series RC is about 50 ns. An open-drain signal needs its own pull-up. Check high voltage and rise time with the probes attached.

|Channel|Interpretation|
|---|---|
|D0|UART RX, idle high, 8N1, optional falling trigger|
|D1 / D2 / D3|SPI clock, MOSI and active-low select, mode 0, MSB first|
|D4 / D5|I²C clock and data, START, repeated START, byte, ACK/NACK and STOP|
|D6|PWM frequency and duty over complete cycles|
|D7|Unassigned digital input|

## Acquisition design

HSI 8 MHz, TIM2 prescaler 0 and ARR 15 request one sample every 2 µs. DMA1 channel 2 reads the low halfword of GPIOA IDR and stores the low byte. One 8192-byte circular buffer gives 16.384 ms nominal coverage. The UART is idle during sampling. Command c waits for the first wrap. Command t collects prehistory, clears stale EXTI0 pending status and polls for a D0 falling edge for up to 3 s. DMA runs for about 4096 additional samples before stopping. Polling and DMA latency move the edge slightly from center. The dashed line indicates the nominal center. The capture is read out in chronological order directly from the ring.

L1 response uses two ASCII tag bytes, status u8, echoed command byte, nominal sample rate u32 little-endian and 8192 bytes on success. Final CRC-16/CCITT-FALSE is little-endian over header and payload. Status 1 is trigger timeout and 2 is DMA timeout or transfer error. Both omit samples. An 8202-byte success takes about 0.712 s at 115200 8N1. There is dead time between captures. DMA request loss may be silent. Confirm sample spacing with an external clock before relying on timing.

## Use

Cross PA9 TX and PA10 RX to a USB UART adapter and connect ground. Replace COM4 as needed.

```powershell
python analyzer.py --demo
python analyzer.py --port COM4 --trigger --baud 9600 --out recordings/bus01
python analyzer.py --replay recordings/bus01.bin --baud 9600 --out recordings/replay01
```

Omit --trigger for immediate capture. The baud option describes D0, independent of the host link. [Example VCD](demo.vcd) · [Decoded events](demo.csv) · [Synthetic binary frame](demo.bin). View VCD in GTKWave. The example contains UART OK, SPI A5 3C, I²C raw address byte 90 and data 2D, plus 1 kHz PWM at 35%. The parser reports raw I²C bytes, so 90 represents seven-bit address 48 hex with write direction. Decoders run on fixed lanes. Unrelated activity may be interpreted as a protocol.

## Bench acceptance plan

Begin with a known 3.3 V 1 kHz square wave on D6. Compare measured frequency with a counter and duty with a scope over ten records. Target within 3% frequency and two percentage points duty. With 2 µs resolution, a one-sample width change represents 0.2 percentage points at 1 kHz before clock error. Test 9600 baud UART with 0x55 and an invalid stop bit. Verify known 10 kHz SPI transactions and 10 kHz I²C ACK and NACK traces. Keep at least ten samples per clock period as a starting condition. Test trigger timeout with D0 held high. Compare the nominal middle edge against the actual falling sample. Sweep clock rate to identify limits and document any missing edges. No physical pass is claimed.

## Reproduce the checks

Use PowerShell 7, Python with the packages in requirements.txt, Arm GNU tools and Zig 0.14.1. Run from the repository root.

```powershell
python -m pip install -r requirements.txt
./build.ps1
./check.ps1
```

The build script discovers arm-none-eabi-gcc on PATH or under C:/ST. Pass -Compiler with a full GCC path if needed. check.ps1 accepts -Python and -Zig paths. See [build output](build.log) and [host test output](tests.log). Host tests exercise the actual C packet code with a substitute byte sink. They do not execute the peripherals. The register layer and startup are adapted from CoreDrive-STM32. Use a separate CoreBoard for each instrument if running both simultaneously. Flash instrument.hex over SWD with the target powered separately and a shared ground. Use only 3.3 V UART logic, 115200 8N1. The firmware takes over the MCU and replaces its previous application.

## Hardware files

Open the project under hardware in KiCad 10.0.7. [BOM in pin order](hardware/bom.csv) · [ERC](hardware/erc.txt) · [DRC and schematic parity](hardware/drc.txt) · [Placement](hardware/placement.csv).

Two copper layers, 1.6 mm FR-4, proposed 1 oz copper, top assembly, 2.54 mm vertical headers. Use 0603 X7R capacitors where fitted and 1% resistors unless specified. The square connector pad marks pin 1. Placement coordinates are absolute KiCad mm, positive Y down. Confirm orientation, stack, clearances, hole sizes and footprint compatibility with the fabricator before release. The archive contains Gerber and metric drill files. A clean design check does not establish electrical performance.

The KiCad files are editable directly. To regenerate the original design in a disposable copy, run board.py inside hardware with KiCad's bundled Python and Windows footprint library. This overwrites board, schematic and BOM. Repeat ERC, DRC with schematic parity and manufacturing exports after changes.

Reference for the peripheral registers and DMA assignments is ST [RM0008](https://www.st.com/resource/en/reference_manual/rm0008-stm32f101xx-stm32f102xx-stm32f103xx-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf).

### Captures starting mid-byte

If chip select is already low at the first sample, the SPI decoder marks a partial start. It waits until select goes high and a new transaction begins before interpreting bytes. This prevents arbitrary byte alignment in the first transaction. The regression test joins a cropped transaction to a complete one and expects only the two bytes in the latter.

## Source checks

Install Python 3.12 or later and a host GCC toolchain or Zig 0.14.1. Install dependencies with `python -m pip install -r requirements.txt`. Run `python verify.py` in this directory. The [GitHub workflow](.github/workflows/checks.yml) runs the same host checks. Hardware verification is separate.
