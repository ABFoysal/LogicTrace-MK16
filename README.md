# LogicTrace-MK16 · Eight-channel digital acquisition

A passive adapter connects eight digital lines to a timer-driven capture buffer. The host decodes UART, SPI and I²C and exports waveforms for inspection.

**KiCad 10 · STM32F103 · GTKWave**

![KiCad render of the unbuilt probe adapter. The input pins share a common ground.](Images/board.png)

*KiCad render of the unbuilt probe adapter. The input pins share a common ground.*

## Results

Synthetic tests recover UART characters OK, SPI bytes A5 and 3C, I²C bytes 90 and 2D with acknowledgements, and a 1 kHz PWM waveform at 35% duty. The SPI decoder discards partial transactions at the start of a capture.

![One of eight identical input paths. J1 connects to the signal and J2 to the STM32.](Images/front-end.svg)

*One of eight identical input paths. J1 connects to the signal and J2 to the STM32.*

![Synthetic digital signals and decoded events. The time scale uses the nominal sampling rate.](Results/demo.png)

*Synthetic digital signals and decoded events. The time scale uses the nominal sampling rate.*

## Key specifications

| Parameter | Design basis |
|---|---|
| Interface | 36 × 34 mm adapter, 3.3 V logic only |
| Inputs | D0–D7 to PA0–PA7, 1 kΩ series and 100 kΩ pull-down |
| Acquisition | 500 kS/s nominal, 2 µs sample interval |
| Buffer | 8,192 bytes, 16.384 ms per capture |

## Working principle

TIM2 triggers DMA reads from GPIOA. Each byte stores eight simultaneous logic levels. The circular buffer retains pre-trigger data. A falling edge on D0 starts the final capture interval. UART readout begins after acquisition stops.

At ten samples per cycle, a first test clock is 50 kHz or slower. A 1 MHz clock cannot be resolved. For a 1 kHz waveform one sample shifts the duty estimate by 0.2 percentage points. With an assumed 50 pF probe load, the 1 kΩ input gives about 50 ns RC. Verify rise time with the probes attached and compare frequency with a counter. See the [bench plan](Hardware/operation.md).

## Engineering files

[Board render](Images/board.png) · [KiCad](KiCad/LogicTrace-MK16.kicad_pro) · [Schematic](Hardware/LogicTrace-MK16.svg) · [BOM](Hardware/bom.csv) · [Fabrication](Fabrication/) · [Firmware](Firmware/) · [VCD](Results/demo.vcd) · [Events](Results/demo.csv) · [Host test log](Results/tests.log)

[Editable schematic](KiCad/LogicTrace-MK16.kicad_sch) · [PCB layout](KiCad/LogicTrace-MK16.kicad_pcb)

[Build configuration](Firmware/build.ps1) · [Host tests](Tests/) · [Decoder](Tools/analyzer.py)

[Reproduction instructions](Docs/reproduce.md) · [Automated checks](.github/workflows/checks.yml)

## Verification and limitations

The ARM build, KiCad checks and 13 Python tests passed. There is no isolation, level shifting or active overvoltage protection. Trigger latency, clock accuracy and sustained DMA throughput have no physical measurements.
