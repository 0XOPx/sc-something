from dataclasses import dataclass, field
from typing import Sequence


@dataclass
class Channel:
    number: int
    kind: str
    enabled: bool = False
    volume: int = 255
    pan: int = 128
    frequency_hz: int = 440
    phase: int = 0
    duty: int = 25
    noise_state: int = 1
    pcm_data: Sequence[int] = field(default_factory=tuple)
    pcm_position: int = 0
    pcm_rate_hz: int = 32_000
    pcm_rate_phase: int = 0
    pcm_loop: bool = False
    pcm_loop_start: int = 0
    pcm_loop_end: int = 0
    paused: bool = False

    def set_volume(self, value: int) -> None:
        if not 0 <= value <= 255:
            raise ValueError("Volume must be between 0 and 255")
        self.volume = value

    def set_pan(self, value: int) -> None:
        if not 0 <= value <= 255:
            raise ValueError("Pan must be between 0 and 255")
        self.pan = value

    def set_frequency(self, value: int) -> None:
        if value < 0:
            raise ValueError("Frequency cannot be negative")
        self.frequency_hz = value

    def set_duty(self, value: int) -> None:
        if self.kind != "pulse":
            raise ValueError("Duty cycle is only available on pulse channels")
        if value not in (12, 13, 25, 35):
            raise ValueError("Supported duty cycles are 12.5%, 25%, and 35%")
        self.duty = value

    def load_pcm(
        self,
        samples: Sequence[int],
        sample_rate: int,
        loop: bool = False,
        loop_start: int = 0,
        loop_end: int | None = None,
    ) -> None:
        if self.kind != "pcm16":
            raise ValueError("Only dedicated PCM16 channels support this PCM loader")
        if not 8_000 <= sample_rate <= 32_000:
            raise ValueError("PCM sample rate must be between 8000 and 32000 Hz")
        data = tuple(int(sample) for sample in samples)
        if any(sample < -32768 or sample > 32767 for sample in data):
            raise ValueError("PCM samples must be signed 16-bit integers")
        end = len(data) if loop_end is None else loop_end
        if not 0 <= loop_start <= end <= len(data):
            raise ValueError("Invalid PCM loop boundaries")
        self.pcm_data = data
        self.pcm_position = 0
        self.pcm_rate_hz = sample_rate
        self.pcm_rate_phase = 0
        self.pcm_loop = loop
        self.pcm_loop_start = loop_start
        self.pcm_loop_end = end
        self.paused = False
        self.enabled = bool(data)

    def play(self) -> None:
        if self.pcm_data:
            self.paused = False
            self.enabled = True

    def pause(self) -> None:
        if self.enabled:
            self.paused = True

    def resume(self) -> None:
        if self.pcm_data:
            self.paused = False
            self.enabled = True

    def stop(self) -> None:
        self.enabled = False
        self.paused = False
        self.pcm_position = 0
        self.pcm_rate_phase = 0
