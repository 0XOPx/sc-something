# Moonlight SC1

Moonlight SC1 is a software model and emulator project for the Moonlight SC1 sound chip.

The emulator is written in Python.

## Current target architecture

- 22 channels
- 2 pulse channels
- 2 triangle channels
- 2 sawtooth channels
- 6 dedicated 16-bit PCM channels
- 4 noise channels
- 6 four-operator FM channels
- FM6 includes the special 4-bit PCM hardware mode
- 3.579545 MHz master clock
- Fixed 32,000 Hz output
- Mono and stereo output
- 8-bit per-channel volume
- Independent channel panning
- Integer-based mixing and quantizing output
- ADSR envelopes, vibrato, tremolo, and arpeggios
- Reverb, chorus, and delay
- 8-bit and 16-bit register access
- Parallel and serial host interfaces
- IRQ, DMA, timers, and status flags

## Development status

The hardware specification is still being formalized. The first software milestone is the Python core model: channel definitions, chip configuration, register-space layout, and deterministic integer output.

Features whose hardware behavior has not yet been fully specified will be added behind explicit interfaces rather than guessed.

## Requirements

- Python 3.10 or newer

The initial core uses only the Python standard library.

## Running tests

```powershell
python -m unittest discover -s sc1/tests -v
```
