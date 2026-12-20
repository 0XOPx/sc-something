# Moonlight SC1

Moonlight SC1 is a Python sound-chip emulator with both a standalone command-line program and an importable library.

## Current hardware target

- 22 channels: 2 pulse, 2 triangle, 2 sawtooth, 6 PCM, 4 noise, and 6 four-operator FM
- Dedicated PCM channels use signed 16-bit samples at 8,000–32,000 Hz
- FM6 has the special 4-bit PCM hardware mode
- 3.579545 MHz master clock
- Fixed 32,000 Hz output
- Mono and stereo output
- 8-bit channel volume and independent panning
- Integer-based audio processing
- Hardware envelopes, modulation, arpeggios, and effects are planned parts of the target design
- 8-bit and 16-bit register access

## Project layout

- `moonlight_sc1/` contains the reusable Python library and emulator core
- `tests/` contains the automated test suite
- `pyproject.toml` defines installation and the standalone command

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies

## Install the library

Run these commands from this `sc1` directory:

```powershell
python -m pip install -e .
```

Then use it from another Python program:

```python
from moonlight_sc1 import SC1

chip = SC1()
chip.channel(1).enabled = True
chip.channel(1).frequency_hz = 440
audio_frames = chip.render(32000)
```

## Run standalone

After installation:

```powershell
sc1 --frames 32000 --mode stereo --output sc1-output.wav
```

Or without installing:

```powershell
python -m moonlight_sc1.cli --frames 32000 --mode stereo --output sc1-output.wav
```

## Run tests

From this `sc1` directory:

```powershell
python -m unittest discover -s tests -v
```

## Implementation status

This is the first runnable emulator foundation. Pulse, triangle, sawtooth, noise, PCM playback, channel volume, panning, mono/stereo mixing, reset, and basic register storage are implemented.

The four-operator FM synthesizer, FM6's 4-bit PCM mode, ADSR, vibrato, tremolo, arpeggios, effects, DMA, IRQ behavior, hardware timers, serial/parallel bus timing, and exact SC1 DAC quantization are not implemented yet. Their behavior will be added in later development stages rather than approximated as finished hardware.

The WAV writer currently exports signed 16-bit host audio. This is the emulator's output container format, not a finalized statement of the chip's internal DAC resolution.
