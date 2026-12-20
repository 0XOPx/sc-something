from collections.abc import Iterable

from .channels import Channel
from .config import (
    CHANNEL_COUNT,
    CHANNEL_LAYOUT,
    MASTER_CLOCK_HZ,
    OUTPUT_RATE_HZ,
)
from .dsp import (
    apply_pan,
    apply_volume,
    mix_mono,
    mix_stereo,
    noise_wave,
    quantize_dac,
    pulse_wave,
    sawtooth_wave,
    triangle_wave,
)
from .fm import FMVoice
from .registers import RegisterMap


class SC1:
    def __init__(self) -> None:
        self.master_clock_hz = MASTER_CLOCK_HZ
        self.output_rate_hz = OUTPUT_RATE_HZ
        self.output_mode = "stereo"
        self.registers = RegisterMap()
        self.channels = self._create_channels()
        self.fm_voices = self._create_fm_voices()
        self.frame_count = 0

    @staticmethod
    def _create_channels() -> list[Channel]:
        channels: list[Channel] = []
        for kind, first, last in CHANNEL_LAYOUT:
            for number in range(first, last + 1):
                channels.append(Channel(number=number, kind=kind))
        if len(channels) != CHANNEL_COUNT:
            raise RuntimeError("SC1 channel layout does not match CHANNEL_COUNT")
        return channels

    @staticmethod
    def _create_fm_voices() -> dict[int, FMVoice]:
        return {number: FMVoice(number) for number in range(17, 23)}

    def channel(self, number: int) -> Channel:
        if not 1 <= number <= CHANNEL_COUNT:
            raise IndexError("Channel number must be between 1 and 22")
        return self.channels[number - 1]

    def fm_channel(self, number: int) -> FMVoice:
        if number not in self.fm_voices:
            raise ValueError("FM channel number must be between 17 and 22")
        return self.fm_voices[number]

    def fm_note_on(self, number: int, frequency_hz: int | None = None) -> None:
        voice = self.fm_channel(number)
        voice.note_on(frequency_hz)
        channel = self.channel(number)
        channel.enabled = True
        channel.frequency_hz = voice.base_frequency_hz

    def fm_note_off(self, number: int) -> None:
        self.fm_channel(number).note_off()

    def set_output_mode(self, mode: str) -> None:
        if mode not in ("mono", "stereo"):
            raise ValueError("Output mode must be 'mono' or 'stereo'")
        self.output_mode = mode

    def reset(self) -> None:
        self.channels = self._create_channels()
        self.fm_voices = self._create_fm_voices()
        self.registers = RegisterMap()
        self.frame_count = 0

    def _render_pcm(self, channel: Channel) -> int:
        if channel.paused:
            return 0
        end = channel.pcm_loop_end if channel.pcm_loop else len(channel.pcm_data)
        if channel.pcm_position >= end:
            if channel.pcm_loop and channel.pcm_loop_end > channel.pcm_loop_start:
                channel.pcm_position = channel.pcm_loop_start
            else:
                channel.stop()
                return 0
        sample = int(channel.pcm_data[channel.pcm_position])
        channel.pcm_rate_phase += channel.pcm_rate_hz
        while channel.pcm_rate_phase >= self.output_rate_hz:
            channel.pcm_rate_phase -= self.output_rate_hz
            channel.pcm_position += 1
            if channel.pcm_loop and channel.pcm_position >= channel.pcm_loop_end:
                channel.pcm_position = channel.pcm_loop_start
        return sample

    def _render_channel(self, channel: Channel) -> int:
        if channel.kind == "fm4":
            if not channel.enabled:
                return 0
            return self.fm_voices[channel.number].render(self.output_rate_hz)
        if not channel.enabled:
            return 0
        if channel.kind == "pcm16" and channel.pcm_data:
            return self._render_pcm(channel)
        if channel.kind == "pcm16":
            return 0
        if channel.kind == "pulse":
            sample = pulse_wave(channel.phase, channel.duty)
        elif channel.kind == "triangle":
            sample = triangle_wave(channel.phase)
        elif channel.kind == "sawtooth":
            sample = sawtooth_wave(channel.phase)
        elif channel.kind == "noise":
            sample, channel.noise_state = noise_wave(channel.noise_state)
        else:
            sample = 0
        channel.phase = (channel.phase + (channel.frequency_hz * 65536 // self.output_rate_hz)) & 0xFFFF
        return sample

    def render_frame(self) -> int | tuple[int, int]:
        routed: list[tuple[int, int]] = []
        for channel in self.channels:
            sample = self._render_channel(channel)
            sample = apply_volume(sample, channel.volume)
            routed.append(apply_pan(sample, channel.pan))
        self.frame_count += 1
        if self.output_mode == "mono":
            return quantize_dac(mix_mono(routed))
        left, right = mix_stereo(routed)
        return quantize_dac(left), quantize_dac(right)

    def render(self, frames: int) -> list[int] | list[tuple[int, int]]:
        if frames < 0:
            raise ValueError("Frame count cannot be negative")
        return [self.render_frame() for _ in range(frames)]

    def load_pcm(
        self,
        channel_number: int,
        samples: Iterable[int],
        sample_rate: int,
        loop: bool = False,
        loop_start: int = 0,
        loop_end: int | None = None,
    ) -> None:
        self.channel(channel_number).load_pcm(
            tuple(samples),
            sample_rate,
            loop,
            loop_start,
            loop_end,
        )
