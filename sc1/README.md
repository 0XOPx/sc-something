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
- Fixed 8-bit signed DAC quantization with nearest-level rounding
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

## Use FM synthesis

```python
from moonlight_sc1 import SC1

chip = SC1()
voice = chip.fm_channel(17)
voice.set_algorithm(0)
voice.operators[0].set_multiplier(100)
voice.operators[0].set_detune(0)
voice.operators[0].set_output_level(255)
chip.fm_note_on(17, 440)
audio_frames = chip.render(32000)
chip.fm_note_off(17)
```

Operator multipliers are stored in hundredths: `100` means 1.00x, `150` means 1.50x, and `200` means 2.00x. ADSR times are expressed in output frames. Each operator owns its own envelope.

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

Implemented: channel allocation, pulse, triangle, sawtooth and noise generation, dedicated PCM16 playback, PCM sample-rate conversion, pause/resume, integer volume and panning, mono/stereo mixing, fixed 8-bit signed DAC quantization with nearest-level rounding, basic register storage, reset, four-operator FM synthesis, eight FM routing algorithms, per-operator multiplier/detune/output level, and per-operator ADSR envelopes.

Not implemented yet: FM6's 4-bit PCM mode, vibrato, tremolo, arpeggios, reverb, chorus, delay, DMA, IRQ behavior, hardware timers, serial/parallel bus timing, . These will be developed as separate milestones rather than represented as finished hardware.

The WAV writer exports signed 16-bit host audio, but samples are first quantized through the SC1's 8-bit signed DAC model. Each output sample is rounded to the nearest 8-bit level and expanded back to the signed 16-bit range for WAV storage.
